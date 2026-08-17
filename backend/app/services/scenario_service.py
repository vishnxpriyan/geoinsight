"""
What-If Scenario Simulation Service
Simulates the addition of hypothetical facilities and measures quantitative accessibility gains and service shadow reduction.
"""

from typing import Dict, Any, Optional
import time
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

from app.utils.config import METRIC_COLUMNS, DEFAULT_WEIGHTS
from app.utils.logging import get_logger
from app.utils.errors import AnalysisError
from app.utils.crs import calculate_geodesic_distance_m
from app.services.shadow_service import detect_service_shadows

logger = get_logger(__name__)

def run_what_if_simulation(
    baseline_grid: gpd.GeoDataFrame,
    existing_facilities: Dict[str, gpd.GeoDataFrame],
    hypothetical_service_type: str,
    hypothetical_lat: float,
    hypothetical_lon: float,
    scenario_label: str = "Hypothetical Facility Simulation",
    active_weights: Optional[Dict[str, float]] = None
) -> Dict[str, Any]:
    """
    Run an empirical before-and-after scenario:
    1. Injects a hypothetical facility at (lat, lon)
    2. Recomputes distance to nearest facility for all cells
    3. Recomputes composite accessibility scores
    4. Reclassifies service shadows
    5. Calculates net accessibility improvement and shadow cell reduction
    """
    try:
        if baseline_grid is None or baseline_grid.empty:
            raise AnalysisError("Baseline grid is empty.")
            
        start_t = time.time()
        logger.info(f"Simulating hypothetical {hypothetical_service_type} at ({hypothetical_lat:.4f}, {hypothetical_lon:.4f})...")
        
        sim_grid = baseline_grid.copy()
        
        # Calculate distance from each grid centroid to this new hypothetical facility
        hypo_col = METRIC_COLUMNS.get(hypothetical_service_type, "hospital_distance_m")
        centroids = sim_grid.geometry.centroid
        
        new_dists = []
        for idx in sim_grid.index:
            c_pt = centroids.loc[idx]
            dist_to_hypo = calculate_geodesic_distance_m(c_pt.y, c_pt.x, hypothetical_lat, hypothetical_lon)
            
            # Existing distance
            current_dist = sim_grid.loc[idx, hypo_col] if hypo_col in sim_grid.columns and pd.notna(sim_grid.loc[idx, hypo_col]) else np.inf
            
            # Minimum of existing vs new facility
            min_dist = min(current_dist, dist_to_hypo)
            new_dists.append(min_dist)
            
        sim_grid[hypo_col] = new_dists
        
        # Recompute accessibility score
        weights = active_weights or DEFAULT_WEIGHTS
        norm_weights = {}
        total_w = sum(weights.values())
        if total_w > 0:
            norm_weights = {k: v / total_w for k, v in weights.items()}
            
        score_acc = np.zeros(len(sim_grid))
        for s_name, w in norm_weights.items():
            c_name = METRIC_COLUMNS[s_name]
            if c_name in sim_grid.columns:
                max_v = sim_grid[c_name].max()
                comp = 1.0 - (sim_grid[c_name] / max_v) if max_v > 0 else np.ones(len(sim_grid))
                score_acc += w * comp.fillna(0.0)
                
        sim_grid["accessibility_score"] = np.round(score_acc * 100.0, 1)
        
        # Re-detect service shadows
        sim_classified_grid = detect_service_shadows(sim_grid, service_focus="All Services")
        
        # Measure differences
        base_mean = float(baseline_grid["accessibility_score"].mean()) if "accessibility_score" in baseline_grid.columns else 0.0
        sim_mean = float(sim_classified_grid["accessibility_score"].mean())
        acc_gain_pct = round(((sim_mean - base_mean) / max(base_mean, 1.0)) * 100.0, 2)
        
        base_shadows = int((baseline_grid["classification"] == "Service Shadow").sum()) if "classification" in baseline_grid.columns else 0
        rem_shadows = int((sim_classified_grid["classification"] == "Service Shadow").sum())
        shadow_reduction = max(0, base_shadows - rem_shadows)
        shadow_red_pct = round((shadow_reduction / max(base_shadows, 1)) * 100.0, 1)
        
        # Calculate population positively impacted
        pop_impacted = 0.0
        if "population" in baseline_grid.columns:
            # Cells that changed from Shadow to Moderate or Good
            improved_mask = (baseline_grid["classification"] == "Service Shadow") & (sim_classified_grid["classification"] != "Service Shadow")
            pop_impacted = float(sim_classified_grid.loc[improved_mask, "population"].sum())
            
        duration = time.time() - start_t
        logger.info(f"Scenario simulation complete in {duration:.2f}s. Shadows reduced by {shadow_reduction} ({shadow_red_pct}%).")
        
        return {
            "scenario_label": scenario_label,
            "service_type": hypothetical_service_type,
            "facility_coordinate": [hypothetical_lat, hypothetical_lon],
            "baseline_accessibility_mean": round(base_mean, 1),
            "simulated_accessibility_mean": round(sim_mean, 1),
            "accessibility_gain_percentage": acc_gain_pct,
            "baseline_shadow_count": base_shadows,
            "remaining_shadow_count": rem_shadows,
            "shadow_reduction_count": shadow_reduction,
            "shadow_reduction_percentage": shadow_red_pct,
            "population_positively_impacted": round(pop_impacted, 0) if "population" in baseline_grid.columns else None,
            "simulated_grid": sim_classified_grid,
            "simulated_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
    except AnalysisError:
        raise
    except Exception as e:
        logger.error(f"Scenario simulation failed: {e}")
        raise AnalysisError(f"Scenario simulation failed: {str(e)}")

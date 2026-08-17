"""
Service Shadow Detection Service
Classifies spatial grid cells into Good, Moderate, and Service Shadow areas with explicit rule-based explanations.
"""

from typing import Dict, Any, Optional
import numpy as np
import pandas as pd
import geopandas as gpd

from app.utils.config import (
    METRIC_COLUMNS, DEFAULT_HOSPITAL_THRESHOLD_KM, DEFAULT_SCHOOL_THRESHOLD_KM, DEFAULT_BUS_THRESHOLD_KM
)
from app.utils.logging import get_logger
from app.utils.errors import AnalysisError

logger = get_logger(__name__)

def detect_service_shadows(
    grid: gpd.GeoDataFrame,
    service_focus: str = "All Services",
    thresholds: Optional[Dict[str, float]] = None,
    population_threshold: Optional[float] = None
) -> gpd.GeoDataFrame:
    """
    Classify grid cells:
    - Service Shadow: Distance exceeds threshold for essential services
    - Moderate: Distance is between 60% and 100% of threshold
    - Good: Distance is <= 60% of threshold
    """
    try:
        if grid is None or grid.empty:
            raise AnalysisError("Analysis grid is empty.")
            
        result = grid.copy()
        
        # Default thresholds in metres
        thresh = {
            "Hospital": (DEFAULT_HOSPITAL_THRESHOLD_KM * 1000.0),
            "School": (DEFAULT_SCHOOL_THRESHOLD_KM * 1000.0),
            "Bus Stop": (DEFAULT_BUS_THRESHOLD_KM * 1000.0)
        }
        if thresholds:
            if "hospital_threshold_m" in thresholds:
                thresh["Hospital"] = thresholds["hospital_threshold_m"]
            if "school_threshold_m" in thresholds:
                thresh["School"] = thresholds["school_threshold_m"]
            if "bus_threshold_m" in thresholds:
                thresh["Bus Stop"] = thresholds["bus_threshold_m"]
                
        # Target services
        target_services = ["Hospital", "School", "Bus Stop"] if service_focus == "All Services" else [service_focus]
        active_cols = [METRIC_COLUMNS[s] for s in target_services if METRIC_COLUMNS.get(s) in result.columns]
        
        if not active_cols:
            raise AnalysisError("No distance metrics found on grid. Please run Accessibility Analysis first.")
            
        # Check condition for each service
        shadow_mask = np.zeros(len(result), dtype=bool)
        moderate_mask = np.zeros(len(result), dtype=bool)
        
        reasons = []
        for i in range(len(result)):
            row = result.iloc[i]
            is_shadow = False
            is_mod = False
            deficit_notes = []
            moderate_notes = []
            good_notes = []
            
            for svc in target_services:
                col = METRIC_COLUMNS[svc]
                t_val = thresh[svc]
                
                if col in row and pd.notna(row[col]):
                    dist_m = float(row[col])
                    dist_km = dist_m / 1000.0
                    
                    if dist_m > t_val:
                        is_shadow = True
                        deficit_notes.append(f"{svc} is {dist_km:.2f} km away (limit: {t_val/1000:.1f} km)")
                    elif dist_m > (t_val * 0.6):
                        is_mod = True
                        moderate_notes.append(f"{svc} is {dist_km:.2f} km away (sub-optimal)")
                    else:
                        good_notes.append(f"{svc} is {dist_km:.2f} km away (accessible)")
                else:
                    deficit_notes.append(f"{svc} data unavailable in this zone")
                    
            # Check optional population condition
            if is_shadow and population_threshold is not None and "population" in row and pd.notna(row["population"]):
                pop = float(row["population"])
                if pop < population_threshold:
                    # Downgrade to moderate if sparsely populated
                    is_shadow = False
                    is_mod = True
                    deficit_notes.append(f"Population {pop:.0f} is below priority threshold {population_threshold:.0f}")
                    
            if is_shadow:
                classification = "Service Shadow"
                reason_text = "Critical Accessibility Deficit: " + "; ".join(deficit_notes)
            elif is_mod:
                classification = "Moderate"
                reason_text = "Moderate Service Coverage: " + "; ".join(moderate_notes or deficit_notes or good_notes)
            else:
                classification = "Good"
                reason_text = "Well Served: " + "; ".join(good_notes)
                
            shadow_mask[i] = is_shadow
            moderate_mask[i] = is_mod and not is_shadow
            reasons.append(reason_text)
            
        result["classification"] = "Good"
        result.loc[moderate_mask, "classification"] = "Moderate"
        result.loc[shadow_mask, "classification"] = "Service Shadow"
        result["classification_reason"] = reasons
        
        logger.info(
            f"Service shadow classification: {int(shadow_mask.sum())} Shadow, "
            f"{int(moderate_mask.sum())} Moderate, "
            f"{len(result) - int(shadow_mask.sum()) - int(moderate_mask.sum())} Good."
        )
        return result
        
    except AnalysisError:
        raise
    except Exception as e:
        logger.error(f"Service shadow detection failed: {e}")
        raise AnalysisError(f"Service shadow analysis failed: {str(e)}")

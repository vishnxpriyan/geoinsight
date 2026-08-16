"""
Service Shadow Detection Service

Classifies grid cells based on accessibility metrics to identify underserved areas.
"""

import numpy as np
import pandas as pd
from utils.config import METRIC_COLUMNS
from utils.logging import get_logger
from utils.errors import AnalysisError

logger = get_logger(__name__)


def detect_service_shadows(grid, service, threshold_m, population_threshold=None):
    """
    Classify grid cells as service shadow areas based on accessibility.
    
    Classification logic:
    - SERVICE SHADOW: Poor accessibility (distance > threshold)
    - MODERATE: Medium accessibility (distance > 60% of threshold)
    - GOOD: Strong accessibility (distance <= 60% of threshold)
    
    Args:
        grid: GeoDataFrame with accessibility columns
        service: Service type ("Hospital", "School", "Bus Stop", "All Services")
        threshold_m: Maximum acceptable distance in metres
        population_threshold: Optional minimum population to be classified as shadow
        
    Returns:
        GeoDataFrame: Grid with classification column and reason
        
    Raises:
        AnalysisError: If classification fails
    """
    try:
        logger.info(
            f"Detecting service shadows: service={service}, "
            f"threshold={threshold_m}m, pop_threshold={population_threshold}"
        )
        
        result = grid.copy()
        
        # Get relevant distance columns
        cols = (
            list(METRIC_COLUMNS.values())
            if service == "All Services"
            else [METRIC_COLUMNS[service]]
        )
        
        available = [c for c in cols if c in result.columns and result[c].notna().any()]
        
        if not available:
            raise AnalysisError(
                f"No calculated accessibility data available for {service}. "
                f"Run accessibility analysis first."
            )
        
        logger.info(f"Using distance columns: {available}")
        
        # Calculate underserved classification
        # Consider a grid underserved if ANY service is beyond threshold
        underserved = result[available].max(axis=1) > threshold_m
        
        logger.info(f"Grids beyond threshold: {underserved.sum()} of {len(result)}")
        
        # Apply population threshold if specified
        if population_threshold is not None:
            if "population" not in result.columns:
                raise AnalysisError(
                    "Population threshold requires a validated population dataset"
                )
            
            population_mask = result["population"] >= population_threshold
            logger.info(f"Grids above population threshold: {population_mask.sum()}")
            
            underserved = underserved & population_mask
            logger.info(
                f"Grids classified as shadow "
                f"(underserved AND populated): {underserved.sum()}"
            )
        
        # Classification
        # Moderate: between 60-100% of threshold
        moderate = (
            (result[available].max(axis=1) > threshold_m * 0.6) &
            (result[available].max(axis=1) <= threshold_m)
        )
        
        # Assign classifications
        result["classification"] = "Good"
        result.loc[moderate, "classification"] = "Moderate"
        result.loc[underserved, "classification"] = "Service Shadow"
        
        # Add reason column
        result["classification_reason"] = ""
        
        for idx in result.index:
            distances = {
                svc: result.loc[idx, METRIC_COLUMNS[svc]]
                for svc in ["Hospital", "School", "Bus Stop"]
                if METRIC_COLUMNS[svc] in result.columns
            }
            
            max_distance = max(
                (d for d in distances.values() if pd.notna(d)),
                default=0
            )
            
            classification = result.loc[idx, "classification"]
            
            if classification == "Service Shadow":
                reason_parts = []
                for svc, dist in distances.items():
                    if pd.notna(dist) and dist > threshold_m:
                        reason_parts.append(
                            f"{svc}: {dist:.0f}m (threshold: {threshold_m}m)"
                        )
                
                if population_threshold is not None and "population" in result.columns:
                    pop = result.loc[idx, "population"]
                    if pd.notna(pop):
                        reason_parts.append(
                            f"Population: {pop:.0f} (threshold: {population_threshold})"
                        )
                
                result.loc[idx, "classification_reason"] = (
                    "Poor accessibility and populated area. " +
                    " | ".join(reason_parts)
                )
            
            elif classification == "Moderate":
                reason_parts = []
                for svc, dist in distances.items():
                    if pd.notna(dist):
                        reason_parts.append(f"{svc}: {dist:.0f}m")
                
                result.loc[idx, "classification_reason"] = (
                    f"Moderate accessibility. " + " | ".join(reason_parts)
                )
            
            else:  # Good
                reason_parts = []
                for svc, dist in distances.items():
                    if pd.notna(dist):
                        reason_parts.append(f"{svc}: {dist:.0f}m")
                
                result.loc[idx, "classification_reason"] = (
                    f"Good accessibility. " + " | ".join(reason_parts)
                )
        
        # Summary statistics
        summary = result["classification"].value_counts()
        logger.info(f"Classification summary:\n{summary}")
        
        return result
        
    except AnalysisError:
        raise
    except Exception as e:
        logger.error(f"Service shadow detection failed: {str(e)}")
        raise AnalysisError(f"Could not detect service shadows: {str(e)}")

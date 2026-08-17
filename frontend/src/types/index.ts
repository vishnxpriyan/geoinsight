export interface StudyArea {
  label: string;
  center: [number, number]; // [lat, lon]
  bbox: [number, number, number, number]; // [min_lat, min_lon, max_lat, max_lon]
  area_km2: number;
  boundary_geojson: any;
  source: string;
  timestamp: string;
}

export interface OSMStatus {
  is_loaded: boolean;
  retrieved_at?: string;
  source: string;
  counts: Record<string, number>;
  layers: Record<string, any>;
  road_network_loaded: boolean;
  road_nodes_count: number;
  road_edges_count: number;
}

export interface GridSummary {
  total_cells: number;
  grid_size_m: number;
  crs: string;
  grid_geojson: any;
  created_at: string;
}

export interface WeightConfig {
  hospital: number;
  school: number;
  bus_stop: number;
}

export interface AccessibilitySummary {
  total_grids: number;
  mean_score: number;
  min_score: number;
  max_score: number;
  formula_used: string;
  active_weights: Record<string, number>;
  network_routing_active: boolean;
  grid_geojson: any;
  analyzed_at: string;
}

export interface ShadowDistributionItem {
  classification: string;
  count: number;
  percentage: number;
  affected_population?: number;
}

export interface ShadowSummary {
  total_grids: number;
  good_count: number;
  moderate_count: number;
  shadow_count: number;
  distribution: ShadowDistributionItem[];
  thresholds_applied: Record<string, number>;
  grid_geojson: any;
  analyzed_at: string;
}

export interface PopulationSummary {
  total_population: number;
  mean_density_per_km2: number;
  max_grid_population: number;
  shadow_population?: number;
  shadow_population_percentage?: number;
  grids_with_population: number;
  grid_geojson: any;
  attached_at: string;
}

export interface CandidateSiteItem {
  candidate_id: string;
  latitude: number;
  longitude: number;
  suitability_score: number;
  distance_to_shadow_m: number;
  distance_to_existing_facility_m?: number;
  population_served_estimate?: number;
  shadow_grids_served: number;
  spatial_reason: string;
  disclaimer: string;
}

export interface RecommendationSummary {
  target_service: string;
  candidate_count: number;
  top_candidates: CandidateSiteItem[];
  candidates_geojson: any;
  formula_description: string;
  mandatory_disclaimer: string;
  generated_at: string;
}

export interface MLMetrics {
  model_type: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  confusion_matrix: number[][];
  classes: string[];
  n_train_samples: number;
  n_test_samples: number;
  classification_report: string;
  training_timestamp: string;
}

export interface MLTrainResult {
  model_id: string;
  metrics: MLMetrics;
  feature_importances?: { feature: string; importance: number }[];
}

export interface ScenarioResult {
  scenario_label: string;
  service_type: string;
  facility_coordinate: [number, number];
  baseline_accessibility_mean: number;
  simulated_accessibility_mean: number;
  accessibility_gain_percentage: number;
  baseline_shadow_count: number;
  remaining_shadow_count: number;
  shadow_reduction_count: number;
  shadow_reduction_percentage: number;
  population_positively_impacted?: number;
  baseline_geojson: any;
  simulated_geojson: any;
  simulated_at: string;
  disclaimer: string;
}

export interface UserDataset {
  id: string;
  name: string;
  type: string;
  records: number;
  columns: string[];
  is_spatial: boolean;
  crs?: string;
  uploaded_at: string;
  is_valid: boolean;
}

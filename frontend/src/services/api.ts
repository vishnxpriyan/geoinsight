import axios from 'axios';
import {
  StudyArea, OSMStatus, GridSummary, AccessibilitySummary,
  ShadowSummary, PopulationSummary, RecommendationSummary,
  MLTrainResult, ScenarioResult, UserDataset
} from '../types';

const API_BASE_URL = (import.meta as any).env?.VITE_API_URL || 'http://127.0.0.1:8000';

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000, // 5 min timeout for heavy GIS operations
  headers: {
    'Content-Type': 'application/json',
  },
});

export const api = {
  // Health
  checkHealth: async () => {
    const res = await client.get('/api/health');
    return res.data;
  },

  // Location
  searchLocation: async (query: string): Promise<StudyArea> => {
    const res = await client.post('/api/location/search', { query });
    return res.data;
  },

  createPointBuffer: async (latitude: number, longitude: number, radius_km: number): Promise<StudyArea> => {
    const res = await client.post('/api/location/point-buffer', { latitude, longitude, radius_km });
    return res.data;
  },

  getCurrentLocation: async () => {
    const res = await client.get('/api/location/current');
    return res.data;
  },

  // OSM
  fetchOSM: async (service_types = ['Hospital', 'School', 'Bus Stop'], fetch_roads = true): Promise<OSMStatus> => {
    const res = await client.post('/api/osm/fetch', { service_types, fetch_roads, fetch_supporting: true });
    return res.data;
  },

  getOSMStatus: async (): Promise<OSMStatus> => {
    const res = await client.get('/api/osm/status');
    return res.data;
  },

  // Data Upload & Validation
  uploadDataset: async (formData: FormData): Promise<any> => {
    const res = await client.post('/api/data/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return res.data;
  },

  listDatasets: async (): Promise<{ datasets: UserDataset[]; count: number }> => {
    const res = await client.get('/api/data/list');
    return res.data;
  },

  getDatasetColumns: async (datasetId: string) => {
    const res = await client.get(`/api/data/${datasetId}/columns`);
    return res.data;
  },

  validateDataset: async (datasetId: string) => {
    const res = await client.get(`/api/data/validate/${datasetId}`);
    return res.data;
  },

  validateAllDatasets: async () => {
    const res = await client.get('/api/data/validate/all');
    return res.data;
  },

  // Grid
  createGrid: async (grid_size_m: number = 1000): Promise<GridSummary> => {
    const res = await client.post('/api/grid/create', { grid_size_m });
    return res.data;
  },

  getCurrentGrid: async () => {
    const res = await client.get('/api/grid/current');
    return res.data;
  },

  // Accessibility
  analyzeAccessibility: async (weights?: { hospital: number; school: number; bus_stop: number }, use_network_distance = true): Promise<AccessibilitySummary> => {
    const res = await client.post('/api/accessibility/analyze', { weights, use_network_distance });
    return res.data;
  },

  // Service Shadow
  analyzeServiceShadow: async (service_focus = 'All Services', thresholds?: any): Promise<ShadowSummary> => {
    const res = await client.post('/api/service-shadow/analyze', { service_focus, thresholds });
    return res.data;
  },

  // Population
  attachPopulation: async (dataset_id: string, population_column: string, lat_column?: string, lon_column?: string): Promise<PopulationSummary> => {
    const res = await client.post('/api/population/attach', { dataset_id, population_column, lat_column, lon_column });
    return res.data;
  },

  // Land
  getLandStatus: async () => {
    const res = await client.get('/api/land/status');
    return res.data;
  },

  // Recommendations
  generateRecommendations: async (params: {
    service_target: string;
    min_facility_distance_m?: number;
    max_candidates?: number;
    weights?: { shadow_proximity: number; existing_facility_distance: number; parcel_area_or_coverage: number };
  }): Promise<RecommendationSummary> => {
    const res = await client.post('/api/recommendations/generate', params);
    return res.data;
  },

  getCurrentRecommendations: async () => {
    const res = await client.get('/api/recommendations/current');
    return res.data;
  },

  // ML
  trainMLModel: async (params: {
    dataset_id: string;
    feature_columns: string[];
    target_column: string;
    model_type: string;
    test_size?: number;
  }): Promise<MLTrainResult> => {
    const res = await client.post('/api/ml/train', params);
    return res.data;
  },

  listMLModels: async () => {
    const res = await client.get('/api/ml/models');
    return res.data;
  },

  predictML: async (model_id: string) => {
    const res = await client.post('/api/ml/predict', { model_id });
    return res.data;
  },

  // Explainability
  explainGridCell: async (gridId: string) => {
    const res = await client.get(`/api/explainability/grid/${gridId}`);
    return res.data;
  },

  // What-If Scenario
  simulateScenario: async (params: {
    service_type: string;
    latitude: number;
    longitude: number;
    scenario_label?: string;
  }): Promise<ScenarioResult> => {
    const res = await client.post('/api/scenario/simulate', params);
    return res.data;
  },

  // Reports
  getProjectSummary: async () => {
    const res = await client.get('/api/reports/summary');
    return res.data;
  },

  getDownloadPdfUrl: () => `${API_BASE_URL}/api/reports/download/pdf`,
  getDownloadGridCsvUrl: () => `${API_BASE_URL}/api/reports/download/grid-csv`,
  getDownloadCandidatesCsvUrl: () => `${API_BASE_URL}/api/reports/download/candidates-csv`,
  getDownloadGeoJsonUrl: () => `${API_BASE_URL}/api/reports/download/geojson`,
};

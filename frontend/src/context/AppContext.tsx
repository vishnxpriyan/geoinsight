import React, { createContext, useContext, useState, useEffect } from 'react';
import {
  StudyArea, OSMStatus, GridSummary, AccessibilitySummary,
  ShadowSummary, PopulationSummary, RecommendationSummary,
  MLTrainResult, ScenarioResult, UserDataset
} from '../types';
import { api } from '../services/api';

interface AppContextType {
  currentPage: string;
  setCurrentPage: (page: string) => void;
  studyArea: StudyArea | null;
  setStudyArea: (area: StudyArea | null) => void;
  osmStatus: OSMStatus | null;
  setOsmStatus: (status: OSMStatus | null) => void;
  gridSummary: GridSummary | null;
  setGridSummary: (summary: GridSummary | null) => void;
  accessibility: AccessibilitySummary | null;
  setAccessibility: (acc: AccessibilitySummary | null) => void;
  shadowSummary: ShadowSummary | null;
  setShadowSummary: (shadow: ShadowSummary | null) => void;
  population: PopulationSummary | null;
  setPopulation: (pop: PopulationSummary | null) => void;
  recommendations: RecommendationSummary | null;
  setRecommendations: (rec: RecommendationSummary | null) => void;
  mlResult: MLTrainResult | null;
  setMlResult: (ml: MLTrainResult | null) => void;
  scenario: ScenarioResult | null;
  setScenario: (sc: ScenarioResult | null) => void;
  datasets: UserDataset[];
  refreshDatasets: () => Promise<void>;
  selectedGridId: string | null;
  setSelectedGridId: (id: string | null) => void;
  isBackendHealthy: boolean;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [currentPage, setCurrentPage] = useState<string>('landing');
  const [studyArea, setStudyArea] = useState<StudyArea | null>(null);
  const [osmStatus, setOsmStatus] = useState<OSMStatus | null>(null);
  const [gridSummary, setGridSummary] = useState<GridSummary | null>(null);
  const [accessibility, setAccessibility] = useState<AccessibilitySummary | null>(null);
  const [shadowSummary, setShadowSummary] = useState<ShadowSummary | null>(null);
  const [population, setPopulation] = useState<PopulationSummary | null>(null);
  const [recommendations, setRecommendations] = useState<RecommendationSummary | null>(null);
  const [mlResult, setMlResult] = useState<MLTrainResult | null>(null);
  const [scenario, setScenario] = useState<ScenarioResult | null>(null);
  const [datasets, setDatasets] = useState<UserDataset[]>([]);
  const [selectedGridId, setSelectedGridId] = useState<string | null>(null);
  const [isBackendHealthy, setIsBackendHealthy] = useState<boolean>(true);

  const refreshDatasets = async () => {
    try {
      const res = await api.listDatasets();
      setDatasets(res.datasets);
    } catch (e) {
      console.error('Failed to load datasets', e);
    }
  };

  useEffect(() => {
    const init = async () => {
      try {
        await api.checkHealth();
        setIsBackendHealthy(true);
        refreshDatasets();
      } catch (e) {
        setIsBackendHealthy(false);
      }
    };
    init();
  }, []);

  return (
    <AppContext.Provider
      value={{
        currentPage,
        setCurrentPage,
        studyArea,
        setStudyArea,
        osmStatus,
        setOsmStatus,
        gridSummary,
        setGridSummary,
        accessibility,
        setAccessibility,
        shadowSummary,
        setShadowSummary,
        population,
        setPopulation,
        recommendations,
        setRecommendations,
        mlResult,
        setMlResult,
        scenario,
        setScenario,
        datasets,
        refreshDatasets,
        selectedGridId,
        setSelectedGridId,
        isBackendHealthy,
      }}
    >
      {children}
    </AppContext.Provider>
  );
};

export const useApp = () => {
  const context = useContext(AppContext);
  if (!context) throw new Error('useApp must be used within an AppProvider');
  return context;
};

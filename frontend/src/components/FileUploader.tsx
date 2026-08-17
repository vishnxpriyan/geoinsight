import React, { useState, useRef } from 'react';
import { Upload, CheckCircle2, AlertCircle, FileSpreadsheet, Loader2 } from 'lucide-react';
import { api } from '../services/api';
import { useApp } from '../context/AppContext';

interface FileUploaderProps {
  datasetType: 'population' | 'land' | 'ml_training' | 'other';
  title: string;
  description: string;
  onUploadSuccess?: (data: any) => void;
}

export const FileUploader: React.FC<FileUploaderProps> = ({
  datasetType,
  title,
  description,
  onUploadSuccess,
}) => {
  const { refreshDatasets } = useApp();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [latCol, setLatCol] = useState('');
  const [lonCol, setLonCol] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [uploadResult, setUploadResult] = useState<any | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
      setUploadResult(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file to upload.');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const formData = new FormData();
      formData.append('file', file);
      formData.append('dataset_type', datasetType);
      if (latCol) formData.append('lat_col', latCol);
      if (lonCol) formData.append('lon_col', lonCol);

      const res = await api.uploadDataset(formData);
      setUploadResult(res);
      await refreshDatasets();
      if (onUploadSuccess) onUploadSuccess(res);
    } catch (e: any) {
      setError(e.response?.data?.detail || e.message || 'Upload failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 backdrop-blur-sm space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-100 flex items-center space-x-2">
          <FileSpreadsheet className="h-4 w-4 text-cyan-400" />
          <span>{title}</span>
        </h3>
        <p className="text-xs text-slate-400 mt-1">{description}</p>
      </div>

      <div
        onClick={() => fileInputRef.current?.click()}
        className="p-6 border-2 border-dashed border-slate-700 hover:border-blue-500/60 rounded-xl bg-slate-950/60 flex flex-col items-center justify-center cursor-pointer transition"
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".csv,.xlsx,.xls,.geojson,.json,.gpkg"
          onChange={handleFileChange}
          className="hidden"
        />
        <Upload className="h-8 w-8 text-slate-500 mb-2" />
        <span className="text-xs font-semibold text-slate-300">
          {file ? file.name : 'Click to select CSV, Excel, GeoJSON, or GeoPackage'}
        </span>
        <span className="text-[11px] text-slate-500 mt-1">
          Supported: .csv, .xlsx, .geojson, .gpkg (Max 50MB)
        </span>
      </div>

      {file && file.name.endsWith('.csv') && (
        <div className="grid grid-cols-2 gap-3 pt-2">
          <div>
            <label className="text-[11px] text-slate-400 font-medium">Latitude Column (Optional)</label>
            <input
              type="text"
              placeholder="e.g. lat, latitude"
              value={latCol}
              onChange={(e) => setLatCol(e.target.value)}
              className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
            />
          </div>
          <div>
            <label className="text-[11px] text-slate-400 font-medium">Longitude Column (Optional)</label>
            <input
              type="text"
              placeholder="e.g. lon, longitude"
              value={lonCol}
              onChange={(e) => setLonCol(e.target.value)}
              className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
            />
          </div>
        </div>
      )}

      {error && (
        <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center space-x-2">
          <AlertCircle className="h-4 w-4 shrink-0 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {uploadResult && (
        <div className="p-3.5 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs space-y-1">
          <div className="flex items-center space-x-2 font-bold text-emerald-200">
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
            <span>Dataset Uploaded &amp; Validated</span>
          </div>
          <div className="text-[11px] text-emerald-400/90 font-mono">
            {uploadResult.records} records | {uploadResult.columns?.length} columns | Spatial:{' '}
            {uploadResult.is_spatial ? `Yes (${uploadResult.crs || 'WGS84'})` : 'No'}
          </div>
        </div>
      )}

      <button
        onClick={handleUpload}
        disabled={!file || loading}
        className="w-full py-2 px-4 rounded-lg bg-blue-600 hover:bg-blue-500 disabled:opacity-40 disabled:pointer-events-none text-white text-xs font-semibold shadow-md shadow-blue-600/20 flex items-center justify-center space-x-2 transition"
      >
        {loading ? (
          <>
            <Loader2 className="h-4 w-4 animate-spin" />
            <span>Validating &amp; Ingesting...</span>
          </>
        ) : (
          <span>Upload &amp; Inspect Dataset</span>
        )}
      </button>
    </div>
  );
};

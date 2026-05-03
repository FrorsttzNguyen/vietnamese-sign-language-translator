import React, { useEffect, useMemo, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  Brain,
  CheckCircle2,
  CloudUpload,
  Eye,
  FileVideo,
  Loader2,
  Play,
  RefreshCw,
  Sparkles,
  Upload,
  Video,
  Wand2,
  XCircle
} from "lucide-react";
import "./styles.css";

type Health = {
  status: string;
  llm_enabled: boolean;
  vision_llm_enabled: boolean;
};

type Sample = {
  sample_id: string;
  video_filename: string;
  preview_video_filename: string;
  sentence: string;
  gloss_sequence: string[];
  label: number;
  split: number;
  signer: string;
  vid: string;
  has_video: boolean;
  notes: string;
};

type Normalizer = {
  enabled: boolean;
  provider: string;
  model: string;
  fallback: boolean;
  error: string | null;
};

type TranslateResponse = {
  sample_id: string | null;
  raw_text: string;
  normalized_text: string;
  confidence: number;
  model_name: string;
  latency_ms: number;
  gloss_sequence: string[];
  normalizer: Normalizer;
};

type VisionResponse = {
  sample_id: string | null;
  vision_text: string;
  normalized_text: string;
  confidence: "low" | "medium" | "high";
  model_name: string;
  provider: string;
  fallback: boolean;
  error: string | null;
};

type Mode = "mock" | "vision";

const API_BASE = import.meta.env.VITE_API_BASE || "";
const VIDEO_BASE =
  import.meta.env.VITE_VIDEO_BASE ||
  (window.location.port === "5173" ? "http://127.0.0.1:8080" : API_BASE);

function App() {
  const [health, setHealth] = useState<Health | null>(null);
  const [samples, setSamples] = useState<Sample[]>([]);
  const [selected, setSelected] = useState<Sample | null>(null);
  const [mode, setMode] = useState<Mode>("vision");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("Loading API status...");
  const [result, setResult] = useState<TranslateResponse | VisionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [videoStatus, setVideoStatus] = useState("Select a sample video");
  const [uploadedUrl, setUploadedUrl] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const selectedVideoUrl = useMemo(() => {
    if (!selected?.has_video) return "";
    return `${VIDEO_BASE}/sample-videos/${selected.preview_video_filename}?v=${selected.sample_id}`;
  }, [selected]);

  useEffect(() => {
    async function load() {
      try {
        const [healthData, sampleData] = await Promise.all([
          fetchJson<Health>("/health"),
          fetchJson<Sample[]>("/api/samples")
        ]);
        setHealth(healthData);
        setSamples(sampleData);
        setMessage("Ready. Choose a sample or upload a video.");
      } catch (err) {
        setError(errorMessage(err));
        setMessage("Backend API is not reachable.");
      }
    }
    load();
  }, []);

  useEffect(() => {
    return () => {
      if (uploadedUrl) URL.revokeObjectURL(uploadedUrl);
    };
  }, [uploadedUrl]);

  function chooseSample(sample: Sample) {
    if (uploadedUrl) {
      URL.revokeObjectURL(uploadedUrl);
      setUploadedUrl(null);
    }
    setSelected(sample);
    setResult(null);
    setError(null);
    setVideoStatus("Loading video preview...");
    setMessage(`${sample.sample_id} selected. Use Vision Baseline for video understanding, or Mock Pipeline for the hardcoded sample path.`);
  }

  async function runMockPipeline() {
    if (!selected) return;
    setMode("mock");
    setBusy(true);
    setError(null);
    setMessage("Running mock pipeline: sample ID -> hardcoded raw text -> text normalizer.");
    try {
      const data = await fetchJson<TranslateResponse>(`/api/translate-sample/${selected.sample_id}`, {
        method: "POST"
      });
      setResult(data);
      setMessage(data.normalizer.fallback ? "Mock pipeline returned with normalizer fallback." : "Mock pipeline complete.");
    } catch (err) {
      setError(errorMessage(err));
      setMessage("Mock pipeline failed.");
    } finally {
      setBusy(false);
    }
  }

  async function runVisionBaseline() {
    if (!selected) return;
    setMode("vision");
    setBusy(true);
    setError(null);
    setMessage("Running vision baseline: backend reads local sample video -> Gemini video model.");
    try {
      const data = await fetchJson<VisionResponse>(`/api/vision-baseline/sample/${selected.sample_id}`, {
        method: "POST"
      });
      setResult(data);
      setMessage(data.fallback ? "Vision baseline returned fallback." : "Vision baseline complete.");
    } catch (err) {
      setError(errorMessage(err));
      setMessage("Vision baseline failed.");
    } finally {
      setBusy(false);
    }
  }

  async function uploadVideo(file: File) {
    if (uploadedUrl) URL.revokeObjectURL(uploadedUrl);
    const nextUrl = URL.createObjectURL(file);
    setUploadedUrl(nextUrl);
    setSelected(null);
    setMode("vision");
    setBusy(true);
    setError(null);
    setResult(null);
    setVideoStatus("Uploaded preview loaded locally.");
    setMessage("Uploading video to Gemini vision baseline. This can take 10-30 seconds.");
    try {
      const formData = new FormData();
      formData.append("file", file);
      const data = await fetchJson<VisionResponse>("/api/vision-baseline", {
        method: "POST",
        body: formData
      });
      setResult(data);
      setMessage(data.fallback ? "Upload finished with fallback." : "Upload vision baseline complete.");
    } catch (err) {
      setError(errorMessage(err));
      setMessage("Uploaded video analysis failed.");
    } finally {
      setBusy(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  }

  const visionResult = isVisionResult(result) ? result : null;
  const mockResult = isTranslateResult(result) ? result : null;

  return (
    <main className="app-shell">
      <section className="topbar">
        <div>
          <p className="eyebrow">Vietnamese Sign Language MVP</p>
          <h1>Video Translation Workbench</h1>
        </div>
        <ApiStatus health={health} error={error} />
      </section>

      <section className="layout">
        <aside className="sidebar">
          <div className="sidebar-head">
            <div>
              <h2>Samples</h2>
              <p>{samples.length} local videos</p>
            </div>
            <button className="icon-button" type="button" onClick={() => window.location.reload()} aria-label="Reload">
              <RefreshCw size={18} />
            </button>
          </div>

          <div className="sample-list">
            {samples.length === 0 ? (
              <div className="empty-samples">
                <FileVideo size={26} />
                <strong>No public samples bundled</strong>
                <span>Upload a video to test the vision baseline, or add a private local manifest.</span>
              </div>
            ) : samples.map((sample) => (
              <button
                type="button"
                key={sample.sample_id}
                className={`sample-card ${selected?.sample_id === sample.sample_id ? "active" : ""}`}
                onClick={() => chooseSample(sample)}
              >
                <span className="sample-id">{sample.sample_id}</span>
                <span className="sample-text">{sample.sentence}</span>
                <span className="sample-meta">
                  {sample.label === 1 ? "fingerspelling" : "normal"} · {sample.has_video ? "video ready" : "missing video"}
                </span>
              </button>
            ))}
          </div>
        </aside>

        <section className="workbench">
          <div className="video-panel">
            <div className="video-toolbar">
              <div>
                <h2>{selected ? selected.sample_id : uploadedUrl ? "Uploaded Video" : "Preview"}</h2>
                <p>{selected ? videoStatus : videoStatus}</p>
              </div>
              <label className="upload-button">
                <Upload size={17} />
                Upload
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="video/*"
                  onChange={(event) => {
                    const file = event.target.files?.[0];
                    if (file) uploadVideo(file);
                  }}
                />
              </label>
            </div>

            <div className="video-frame">
              {(selectedVideoUrl || uploadedUrl) ? (
                <video
                  key={selectedVideoUrl || uploadedUrl}
                  src={uploadedUrl || selectedVideoUrl}
                  controls
                  muted
                  playsInline
                  onLoadedMetadata={() => setVideoStatus("Video preview loaded.")}
                  onError={() => setVideoStatus("Preview failed. Backend sample processing may still work.")}
                />
              ) : (
                <div className="video-empty">
                  <FileVideo size={36} />
                  <span>Select a sample or upload a video</span>
                </div>
              )}
            </div>

            {selectedVideoUrl ? (
              <a className="video-link" href={selectedVideoUrl} target="_blank" rel="noreferrer">
                Open preview video directly
              </a>
            ) : null}

            <div className="mode-tabs">
              <button type="button" className={mode === "vision" ? "active" : ""} onClick={() => setMode("vision")}>
                <Eye size={17} />
                Vision Baseline
              </button>
              <button type="button" className={mode === "mock" ? "active" : ""} onClick={() => setMode("mock")}>
                <Brain size={17} />
                Mock Pipeline
              </button>
            </div>

            <div className="actions">
              <button className="primary-button" type="button" disabled={!selected || busy} onClick={runVisionBaseline}>
                {busy && mode === "vision" ? <Loader2 className="spin" size={18} /> : <Sparkles size={18} />}
                Run Vision Baseline
              </button>
              <button className="secondary-button" type="button" disabled={!selected || busy} onClick={runMockPipeline}>
                {busy && mode === "mock" ? <Loader2 className="spin" size={18} /> : <Wand2 size={18} />}
                Run Mock Pipeline
              </button>
            </div>
          </div>

          <div className="result-panel">
            <div className={`message ${error ? "error" : busy ? "busy" : ""}`}>
              {busy ? <Loader2 className="spin" size={18} /> : error ? <XCircle size={18} /> : <CheckCircle2 size={18} />}
              <span>{error || message}</span>
            </div>

            <div className="result-grid">
              <ResultBox
                title={visionResult ? "Vision Text" : "Raw Text"}
                value={visionResult?.vision_text || mockResult?.raw_text || "No output yet."}
                icon={<Video size={18} />}
              />
              <ResultBox
                title="Final Vietnamese"
                value={visionResult?.normalized_text || mockResult?.normalized_text || "Run a mode to see the result."}
                icon={<Activity size={18} />}
              />
            </div>

            <div className="metadata-card">
              <div className="metadata-head">
                <h2>Execution Metadata</h2>
                <span>{result ? "result" : "waiting"}</span>
              </div>
              <pre>{JSON.stringify(result || selected || health || {}, null, 2)}</pre>
            </div>
          </div>
        </section>
      </section>
    </main>
  );
}

function ApiStatus({ health, error }: { health: Health | null; error: string | null }) {
  if (error) {
    return (
      <div className="api-status error">
        <XCircle size={18} />
        API error
      </div>
    );
  }
  if (!health) {
    return (
      <div className="api-status">
        <Loader2 className="spin" size={18} />
        Connecting
      </div>
    );
  }
  return (
    <div className="api-status ready">
      <CheckCircle2 size={18} />
      API ready · {health.vision_llm_enabled ? "Vision on" : "Vision off"}
    </div>
  );
}

function ResultBox({ title, value, icon }: { title: string; value: string; icon: React.ReactNode }) {
  return (
    <article className="result-box">
      <div>
        {icon}
        <span>{title}</span>
      </div>
      <p>{value}</p>
    </article>
  );
}

async function fetchJson<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, options);
  const text = await response.text();
  const data = text ? JSON.parse(text) : {};
  if (!response.ok) {
    throw new Error(data.detail || data.error?.message || JSON.stringify(data));
  }
  return data as T;
}

function errorMessage(error: unknown) {
  return error instanceof Error ? error.message : String(error);
}

function isVisionResult(value: unknown): value is VisionResponse {
  return Boolean(value && typeof value === "object" && "vision_text" in value);
}

function isTranslateResult(value: unknown): value is TranslateResponse {
  return Boolean(value && typeof value === "object" && "raw_text" in value);
}

createRoot(document.getElementById("root")!).render(<App />);

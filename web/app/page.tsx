"use client";

import { useState } from "react";

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

type Step = { name: string; status: "pending" | "in_progress" | "completed" };
type JobState = {
  status: "idle" | "uploading" | "processing" | "completed" | "error";
  jobId?: string;
  progress?: number;
  message?: string;
  steps?: Step[];
  error?: string;
};

export default function Home() {
  const [pptFile, setPptFile] = useState<File | null>(null);
  const [logoFile, setLogoFile] = useState<File | null>(null);
  const [job, setJob] = useState<JobState>({ status: "idle" });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pptFile || !logoFile) return;

    setJob({ status: "uploading", message: "업로드 중..." });

    const fd = new FormData();
    fd.append("ppt_file", pptFile);
    fd.append("logo_file", logoFile);

    try {
      const res = await fetch(`${BACKEND_URL}/api/convert`, { method: "POST", body: fd });
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: "업로드 실패" }));
        throw new Error(err.detail || "업로드 실패");
      }
      const { job_id } = await res.json();
      setJob({ status: "processing", jobId: job_id, progress: 0, message: "처리 시작..." });
      pollProgress(job_id);
    } catch (err) {
      setJob({ status: "error", error: err instanceof Error ? err.message : String(err) });
    }
  };

  const pollProgress = async (jobId: string) => {
    try {
      const res = await fetch(`${BACKEND_URL}/api/progress/${jobId}`);
      const data = await res.json();
      setJob((prev) => ({
        ...prev,
        status: data.status === "completed" ? "completed" : data.status === "error" ? "error" : "processing",
        progress: data.progress,
        message: data.message,
        steps: data.steps,
        error: data.error,
      }));
      if (data.status !== "completed" && data.status !== "error") {
        setTimeout(() => pollProgress(jobId), 600);
      }
    } catch {
      setTimeout(() => pollProgress(jobId), 1200);
    }
  };

  const download = () => {
    if (job.jobId) window.location.href = `${BACKEND_URL}/api/download/${job.jobId}`;
  };

  const reset = () => {
    setPptFile(null);
    setLogoFile(null);
    setJob({ status: "idle" });
  };

  return (
    <main className="flex min-h-screen items-center justify-center p-5">
      <div className="w-full max-w-xl rounded-2xl bg-white p-10 shadow-2xl">
        <h1 className="mb-2 text-2xl font-bold text-slate-800">🎨 Workshop Slide Designer</h1>
        <p className="mb-8 text-sm text-slate-500">
          워크숍 PPT를 브랜드 컬러와 맞춤 레이아웃으로 자동 재디자인
        </p>

        {job.status === "idle" || job.status === "uploading" ? (
          <form onSubmit={handleSubmit} className="space-y-6">
            <FileField
              label="워크숍 PPT 파일 *"
              accept=".pptx"
              file={pptFile}
              onChange={setPptFile}
              icon="📄"
              hint="PPT 파일을 클릭하여 선택"
            />
            <FileField
              label="회사 로고 이미지 *"
              accept=".png,.jpg,.jpeg,.gif"
              file={logoFile}
              onChange={setLogoFile}
              icon="🎯"
              hint="로고를 클릭하여 선택"
            />
            <button
              type="submit"
              disabled={!pptFile || !logoFile || job.status === "uploading"}
              className="w-full rounded-lg bg-gradient-to-r from-indigo-500 to-purple-600 py-3 font-semibold text-white shadow-md transition hover:-translate-y-0.5 hover:shadow-lg disabled:cursor-not-allowed disabled:opacity-50"
            >
              {job.status === "uploading" ? "업로드 중..." : "변환 시작"}
            </button>
          </form>
        ) : null}

        {job.status === "processing" ? (
          <div className="space-y-4">
            <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-200">
              <div
                className="h-full bg-gradient-to-r from-indigo-500 to-purple-600 transition-all"
                style={{ width: `${job.progress ?? 0}%` }}
              />
            </div>
            <p className="text-sm text-slate-600">{job.message ?? "처리 중..."}</p>
            <ul className="space-y-2 text-sm">
              {(job.steps ?? []).map((s, i) => (
                <li key={i} className="flex items-center gap-2 text-slate-600">
                  <span
                    className={`inline-flex h-5 w-5 items-center justify-center rounded-full text-[10px] font-bold text-white ${
                      s.status === "completed"
                        ? "bg-green-500"
                        : s.status === "in_progress"
                          ? "animate-pulse bg-indigo-500"
                          : "bg-slate-300 text-slate-500"
                    }`}
                  >
                    {s.status === "completed" ? "✓" : s.status === "in_progress" ? "●" : "○"}
                  </span>
                  {s.name}
                </li>
              ))}
            </ul>
          </div>
        ) : null}

        {job.status === "completed" ? (
          <div className="rounded-lg border-l-4 border-green-500 bg-green-50 p-5">
            <h3 className="mb-2 font-semibold text-green-800">✅ 변환 완료</h3>
            <p className="mb-3 text-sm text-green-700">재디자인된 PPT를 다운로드하세요.</p>
            <button
              onClick={download}
              className="w-full rounded-lg bg-green-500 py-3 font-semibold text-white transition hover:bg-green-600"
            >
              📥 PPT 다운로드
            </button>
            <button onClick={reset} className="mt-2 w-full rounded-lg py-2 text-sm text-green-700 hover:underline">
              새로 변환하기
            </button>
          </div>
        ) : null}

        {job.status === "error" ? (
          <div className="rounded-lg border-l-4 border-red-500 bg-red-50 p-5">
            <h3 className="mb-2 font-semibold text-red-800">⚠️ 오류 발생</h3>
            <p className="text-sm text-red-700">{job.error}</p>
            <button onClick={reset} className="mt-3 w-full rounded-lg bg-red-500 py-2 text-sm font-semibold text-white">
              다시 시도
            </button>
          </div>
        ) : null}

        <p className="mt-8 text-center text-xs text-slate-400">
          Backend: <code>{BACKEND_URL}</code>
        </p>
      </div>
    </main>
  );
}

function FileField({
  label,
  accept,
  file,
  onChange,
  icon,
  hint,
}: {
  label: string;
  accept: string;
  file: File | null;
  onChange: (f: File | null) => void;
  icon: string;
  hint: string;
}) {
  return (
    <div>
      <label className="mb-2 block text-sm font-medium text-slate-700">{label}</label>
      <label className="flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed border-indigo-400 bg-indigo-50/50 p-8 text-center text-indigo-600 transition hover:border-purple-500 hover:bg-indigo-50">
        <span className="text-lg">{icon} {hint}</span>
        {file ? <span className="mt-2 text-xs font-normal text-slate-500">✓ {file.name}</span> : null}
        <input
          type="file"
          accept={accept}
          onChange={(e) => onChange(e.target.files?.[0] ?? null)}
          className="hidden"
        />
      </label>
    </div>
  );
}

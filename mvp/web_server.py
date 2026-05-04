"""FastAPI 웹 서버 - Workshop Slide Designer"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import os
import tempfile
import json
from datetime import datetime
import sys

# sys.path에 부모 디렉터리 추가
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.brand_analyst import BrandAnalyst
from src.content_extractor import ContentExtractor
from src.classifier import classify_workshop_ppt
from src.slide_builder import SlideBuilder

app = FastAPI(title="Workshop Slide Designer")

# CORS — Vercel 프론트(별도 도메인)에서 호출 허용
# 프로덕션은 ALLOWED_ORIGINS 환경변수로 좁힘.
_origins_env = os.getenv("ALLOWED_ORIGINS", "")
allowed_origins = [o.strip() for o in _origins_env.split(",") if o.strip()] or ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    """Render·Vercel의 헬스체크용. 응답 시간 < 100ms 유지."""
    return {"status": "ok", "service": "workshop-designer-backend"}

# 임시 파일 저장소
TEMP_DIR = Path(tempfile.gettempdir()) / "workshop_designer"
TEMP_DIR.mkdir(exist_ok=True)

# 작업 상태 저장소 (메모리)
jobs = {}


@app.get("/", response_class=HTMLResponse)
async def read_root():
    """메인 페이지"""
    return """
    <!DOCTYPE html>
    <html lang="ko">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Workshop Slide Designer</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 20px;
            }
            
            .container {
                background: white;
                border-radius: 12px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                max-width: 600px;
                width: 100%;
                padding: 40px;
            }
            
            h1 {
                color: #333;
                margin-bottom: 10px;
                font-size: 28px;
            }
            
            .subtitle {
                color: #666;
                margin-bottom: 30px;
                font-size: 14px;
            }
            
            .form-group {
                margin-bottom: 24px;
            }
            
            label {
                display: block;
                color: #333;
                font-weight: 500;
                margin-bottom: 8px;
                font-size: 14px;
            }
            
            .file-input-wrapper {
                position: relative;
                overflow: hidden;
                display: inline-block;
                width: 100%;
            }
            
            .file-input-wrapper input[type=file] {
                position: absolute;
                left: -9999px;
            }
            
            .file-input-label {
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 40px;
                border: 2px dashed #667eea;
                border-radius: 8px;
                background: #f8f9ff;
                cursor: pointer;
                transition: all 0.3s ease;
                color: #667eea;
                font-weight: 500;
            }
            
            .file-input-label:hover {
                background: #f0f2ff;
                border-color: #764ba2;
            }
            
            .file-name {
                display: block;
                margin-top: 8px;
                color: #666;
                font-size: 13px;
                font-weight: normal;
            }
            
            button {
                width: 100%;
                padding: 12px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
            }
            
            button:hover:not(:disabled) {
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
            }
            
            button:disabled {
                opacity: 0.6;
                cursor: not-allowed;
            }
            
            .progress-section {
                display: none;
                margin-top: 30px;
                padding-top: 30px;
                border-top: 1px solid #e0e0e0;
            }
            
            .progress-section.show {
                display: block;
            }
            
            .progress-bar {
                width: 100%;
                height: 6px;
                background: #e0e0e0;
                border-radius: 3px;
                overflow: hidden;
                margin-bottom: 12px;
            }
            
            .progress-fill {
                height: 100%;
                background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
                width: 0%;
                transition: width 0.3s ease;
            }
            
            .progress-text {
                color: #666;
                font-size: 13px;
                margin-bottom: 20px;
            }
            
            .steps {
                list-style: none;
            }
            
            .steps li {
                padding: 10px 0;
                color: #666;
                font-size: 13px;
                display: flex;
                align-items: center;
            }
            
            .step-icon {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                width: 20px;
                height: 20px;
                border-radius: 50%;
                margin-right: 10px;
                font-size: 11px;
                font-weight: bold;
                color: white;
            }
            
            .step-icon.pending {
                background: #e0e0e0;
                color: #999;
            }
            
            .step-icon.done {
                background: #4caf50;
            }
            
            .step-icon.current {
                background: #667eea;
                animation: pulse 1s infinite;
            }
            
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.5; }
            }
            
            .download-section {
                display: none;
                margin-top: 30px;
                padding: 20px;
                background: #f0f9f7;
                border-radius: 8px;
                border-left: 4px solid #4caf50;
            }
            
            .download-section.show {
                display: block;
            }
            
            .download-section h3 {
                color: #2e7d32;
                margin-bottom: 12px;
            }
            
            .download-btn {
                background: #4caf50;
                width: 100%;
                padding: 12px;
                margin-top: 12px;
            }
            
            .download-btn:hover {
                background: #45a049;
            }
            
            .error-section {
                display: none;
                margin-top: 20px;
                padding: 15px;
                background: #ffebee;
                border-radius: 8px;
                border-left: 4px solid #f44336;
                color: #c62828;
                font-size: 13px;
            }
            
            .error-section.show {
                display: block;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎨 Workshop Slide Designer</h1>
            <p class="subtitle">워크숍 PPT를 브랜드 컬러와 맞춤 레이아웃으로 자동 재디자인</p>
            
            <form id="uploadForm">
                <div class="form-group">
                    <label>워크숍 PPT 파일 *</label>
                    <div class="file-input-wrapper">
                        <input type="file" id="pptInput" name="ppt" accept=".pptx" required>
                        <label for="pptInput" class="file-input-label">
                            📄 PPT 파일을 여기로 드래그하거나 클릭
                            <span class="file-name" id="pptName"></span>
                        </label>
                    </div>
                </div>
                
                <div class="form-group">
                    <label>회사 로고 이미지 *</label>
                    <div class="file-input-wrapper">
                        <input type="file" id="logoInput" name="logo" accept=".png,.jpg,.jpeg,.gif" required>
                        <label for="logoInput" class="file-input-label">
                            🎯 로고를 여기로 드래그하거나 클릭
                            <span class="file-name" id="logoName"></span>
                        </label>
                    </div>
                </div>
                
                <button type="submit" id="submitBtn">변환 시작</button>
            </form>
            
            <div id="progressSection" class="progress-section">
                <div class="progress-bar">
                    <div class="progress-fill" id="progressFill"></div>
                </div>
                <div class="progress-text" id="progressText">처리 중...</div>
                <ul class="steps" id="stepsList">
                    <li><span class="step-icon current">●</span> 로고 분석 중...</li>
                    <li><span class="step-icon pending">○</span> PPT 파싱</li>
                    <li><span class="step-icon pending">○</span> 슬라이드 분류</li>
                    <li><span class="step-icon pending">○</span> PPTX 생성</li>
                </ul>
            </div>
            
            <div id="downloadSection" class="download-section">
                <h3>✅ 변환 완료!</h3>
                <p>재디자인된 PPT를 다운로드하세요.</p>
                <button type="button" class="download-btn" onclick="downloadResult()">
                    📥 PPT 다운로드
                </button>
            </div>
            
            <div id="errorSection" class="error-section">
                <strong>⚠️ 오류 발생</strong>
                <p id="errorText"></p>
            </div>
        </div>
        
        <script>
            let currentJobId = null;
            
            // 파일 입력 처리
            document.getElementById('pptInput').addEventListener('change', function(e) {
                const name = e.target.files[0]?.name || '';
                document.getElementById('pptName').textContent = name ? `✓ ${name}` : '';
            });
            
            document.getElementById('logoInput').addEventListener('change', function(e) {
                const name = e.target.files[0]?.name || '';
                document.getElementById('logoName').textContent = name ? `✓ ${name}` : '';
            });
            
            // 폼 제출
            document.getElementById('uploadForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                
                const pptFile = document.getElementById('pptInput').files[0];
                const logoFile = document.getElementById('logoInput').files[0];
                
                if (!pptFile || !logoFile) {
                    showError('PPT 파일과 로고를 모두 선택해주세요.');
                    return;
                }
                
                // 폼 숨기고 진행상황 표시
                document.getElementById('uploadForm').style.display = 'none';
                document.getElementById('progressSection').classList.add('show');
                document.getElementById('downloadSection').classList.remove('show');
                document.getElementById('errorSection').classList.remove('show');
                
                const formData = new FormData();
                formData.append('ppt_file', pptFile);
                formData.append('logo_file', logoFile);
                
                try {
                    const response = await fetch('/api/convert', {
                        method: 'POST',
                        body: formData
                    });
                    
                    if (!response.ok) {
                        const error = await response.json();
                        throw new Error(error.detail || '변환 중 오류가 발생했습니다.');
                    }
                    
                    const data = await response.json();
                    currentJobId = data.job_id;
                    
                    // 진행상황 폴링 시작
                    pollProgress();
                    
                } catch (error) {
                    showError(error.message);
                    resetForm();
                }
            });
            
            async function pollProgress() {
                if (!currentJobId) return;
                
                try {
                    const response = await fetch(`/api/progress/${currentJobId}`);
                    const data = await response.json();
                    
                    // 진행률 업데이트
                    updateProgress(data);
                    
                    // 완료되지 않았으면 다시 폴링
                    if (data.status !== 'completed' && data.status !== 'error') {
                        setTimeout(pollProgress, 500);
                    } else if (data.status === 'completed') {
                        document.getElementById('progressSection').classList.remove('show');
                        document.getElementById('downloadSection').classList.add('show');
                    } else if (data.status === 'error') {
                        showError(data.error || '처리 중 오류가 발생했습니다.');
                        resetForm();
                    }
                } catch (error) {
                    console.error('Progress polling error:', error);
                    setTimeout(pollProgress, 1000);
                }
            }
            
            function updateProgress(data) {
                const steps = data.steps || [];
                const progress = (data.progress || 0);
                
                document.getElementById('progressFill').style.width = progress + '%';
                document.getElementById('progressText').textContent = data.message || '처리 중...';
                
                // 스텝 업데이트
                const stepsList = document.getElementById('stepsList');
                const stepElements = stepsList.querySelectorAll('li');
                stepElements.forEach((el, idx) => {
                    const icon = el.querySelector('.step-icon');
                    icon.className = 'step-icon';
                    if (idx < steps.filter(s => s.status === 'completed').length) {
                        icon.classList.add('done');
                        icon.textContent = '✓';
                    } else if (idx === steps.findIndex(s => s.status === 'in_progress')) {
                        icon.classList.add('current');
                        icon.textContent = '●';
                    } else {
                        icon.classList.add('pending');
                        icon.textContent = '○';
                    }
                });
            }
            
            function downloadResult() {
                if (!currentJobId) return;
                window.location.href = `/api/download/${currentJobId}`;
            }
            
            function showError(message) {
                const errorSection = document.getElementById('errorSection');
                document.getElementById('errorText').textContent = message;
                errorSection.classList.add('show');
            }
            
            function resetForm() {
                document.getElementById('uploadForm').style.display = 'block';
                document.getElementById('progressSection').classList.remove('show');
                document.getElementById('pptInput').value = '';
                document.getElementById('logoInput').value = '';
                document.getElementById('pptName').textContent = '';
                document.getElementById('logoName').textContent = '';
            }
        </script>
    </body>
    </html>
    """


@app.post("/api/convert")
async def convert(ppt_file: UploadFile = File(...), logo_file: UploadFile = File(...)):
    """PPT 변환 API"""
    import uuid
    
    job_id = str(uuid.uuid4())
    job_dir = TEMP_DIR / job_id
    job_dir.mkdir(exist_ok=True)
    
    try:
        # 파일 저장
        ppt_path = job_dir / "input.pptx"
        logo_path = job_dir / "logo.png"
        
        with open(ppt_path, "wb") as f:
            f.write(await ppt_file.read())
        
        with open(logo_path, "wb") as f:
            f.write(await logo_file.read())
        
        # 작업 상태 초기화
        jobs[job_id] = {
            "status": "processing",
            "progress": 0,
            "message": "로고 분석 중...",
            "steps": [
                {"name": "로고 분석", "status": "in_progress"},
                {"name": "PPT 파싱", "status": "pending"},
                {"name": "슬라이드 분류", "status": "pending"},
                {"name": "PPTX 생성", "status": "pending"},
            ],
            "ppt_path": str(ppt_path),
            "logo_path": str(logo_path),
            "job_dir": str(job_dir),
        }
        
        return {"job_id": job_id}
        
    except Exception as e:
        jobs[job_id] = {
            "status": "error",
            "error": str(e),
        }
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/progress/{job_id}")
async def get_progress(job_id: str):
    """진행상황 조회"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    # 실제 처리 진행
    if job.get("status") == "processing":
        try:
            output_path = await process_ppt(job_id, job)
            if output_path:
                job["status"] = "completed"
                job["output_path"] = output_path
                job["progress"] = 100
                job["message"] = "변환 완료!"
        except Exception as e:
            job["status"] = "error"
            job["error"] = str(e)
    
    return job


@app.get("/api/download/{job_id}")
async def download(job_id: str):
    """결과 다운로드"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    if job.get("status") != "completed":
        raise HTTPException(status_code=400, detail="Job not completed")
    
    output_path = job.get("output_path")
    if not output_path or not Path(output_path).exists():
        raise HTTPException(status_code=404, detail="Output file not found")
    
    return FileResponse(
        output_path,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        filename=f"redesigned_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"
    )


async def process_ppt(job_id: str, job: dict) -> str:
    """PPT 실제 처리"""
    ppt_path = job["ppt_path"]
    logo_path = job["logo_path"]
    job_dir = job["job_dir"]
    output_path = Path(job_dir) / "output.pptx"
    
    try:
        # 1. 로고 분석
        job["message"] = "로고 분석 중..."
        job["progress"] = 20
        job["steps"][0]["status"] = "in_progress"
        
        brand_analyst = BrandAnalyst(logo_path)
        tokens = brand_analyst.create_design_tokens()
        
        job["steps"][0]["status"] = "completed"
        job["progress"] = 40
        
        # 2. PPT 파싱
        job["message"] = "PPT 파싱 중..."
        job["steps"][1]["status"] = "in_progress"
        
        extractor = ContentExtractor(ppt_path)
        source_slides = extractor.extract_all_slides()
        
        job["steps"][1]["status"] = "completed"
        job["progress"] = 60
        
        # 3. 슬라이드 분류
        job["message"] = "슬라이드 분류 중..."
        job["steps"][2]["status"] = "in_progress"
        
        classification = classify_workshop_ppt(source_slides)
        
        job["steps"][2]["status"] = "completed"
        job["progress"] = 80
        
        # 4. PPTX 생성
        job["message"] = "PPTX 생성 중..."
        job["steps"][3]["status"] = "in_progress"
        
        builder = SlideBuilder(tokens, logo_path=logo_path)
        builder.build(source_slides, classification, str(output_path))
        
        job["steps"][3]["status"] = "completed"
        job["progress"] = 100
        
        return str(output_path)
        
    except Exception as e:
        raise e


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

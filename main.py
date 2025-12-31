import os
import io
from typing import List
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
from PIL import Image

# ✨ [중요] 아까 누락되었던 안전 설정 모듈을 꼭 가져와야 에러가 안 납니다!
from google.generativeai.types import HarmCategory, HarmBlockThreshold

# 1. API 키 설정
api_key = os.environ.get("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)

# 2. 모델 설정 (민재님이 확인하신 Gemini 3 Pro 모델 사용)
model = genai.GenerativeModel(
    'models/gemini-3-flash-preview', 
    safety_settings={
        HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
    }
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "ON", "message": "민재님의 Gemini 3 AI 서버가 정상 작동 중입니다!"}

@app.post("/generate-blog")
async def generate_blog(
    # 프론트엔드에서 받은 데이터
    place_name: str = Form(...),
    location: str = Form(...),
    visit_date: str = Form(...),
    purpose: str = Form(...),
    menu: str = Form(...),
    keywords: str = Form(...),
    price_eval: str = Form(...),
    rating: int = Form(...),
    secret_tip: str = Form(...),
    images: List[UploadFile] = File(None) 
):
    print(f"📩 요청 도착: {place_name}")
    
    # -------------------------------------------------------------
    # [프롬프트] 민재님이 요청하신 헤키 스타일 & 구조 반영
    # -------------------------------------------------------------
    prompt_text = f"""
    너는 대학생들에게 인기 있는, 감성 충만한 20대 파워 블로거야.
    제공된 [정보]와 [사진]을 바탕으로 네이버 블로그 포스팅을 작성해줘.

    [1. 말투 가이드]
    - 참고 스타일: "왜 줄 서는지 한입 베어물고 바로 납득이 갔어요..🥹", "입에서 살살 녹을 수 있다는 걸 처음 알았어요"
    - 어미: '~했어용', '~답니다', '~구요', '~네요!' 등을 사용하되, 너무 과하지 않게 적절히 섞어서 자연스럽게 작성해.
    - 찐친에게 말하듯 부드럽고 솔직한 감성을 담아줘.

    [2. 글의 구조 (반드시 지킬 것)]
    
    (1) 서론
    - "{visit_date}에 {purpose}로 다녀온 {location}의 숨은 보석 같은 곳을 소개할게요!" 처럼,
      오늘 포스팅할 주제에 대한 기대감을 주는 1~2문장으로 시작해.

    (2) 본론 (사진과 설명)
    - 만약 사진이 있다면, 각 사진마다 아래 포맷을 유지해서 작성해줘:
      
      **[사진]**
      **상황 묘사:** (사진 속 음식이나 분위기를 1~2문장으로 귀엽게 설명)
      **감성 코멘트:** (그 순간 느꼈던 감정이나 주접 멘트. 예: "진짜 비주얼 미쳤다구요...🥺")
    
    - 사진이 없다면 정보만으로 자연스럽게 작성해.

    (3) 결론
    - 총평: 맛({keywords})과 가성비({price_eval})에 대한 솔직한 평가.
    - 꿀팁: "{secret_tip}"을 꼭 언급하며 챙겨주기.
    - 마무리: 다음 포스팅을 기약하는 다정한 인사.

    [3. 시각적 요소]
    - 문단마다 적절한 이모지(✨, 🎀, 🍰, 😂, 🥹 등)를 하나 이상 꼭 사용해.
    - 가독성을 위해 문장이 길어지지 않게 자주 줄바꿈(엔터)을 해줘.
    - 마지막에 해시태그(#) 5개 이상 달아줘.

    [정보]
    - 가게: {place_name} ({location})
    - 메뉴: {menu}
    - 평점: {rating}점
    """

    # AI에게 보낼 데이터 리스트 구성
    inputs = [prompt_text]
    
    if images:
        for img in images:
            content = await img.read()
            image = Image.open(io.BytesIO(content))
            inputs.append(image)

    try:
        # AI 생성 요청
        response = model.generate_content(inputs)
        print("✅ 글쓰기 완료!")
        return {"content": response.text}
    except Exception as e:
        print(f"❌ 에러 발생: {e}") 
        return {"content": None, "error": str(e)}
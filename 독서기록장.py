import streamlit as st
from supabase import create_client, Client
import datetime

# 1. Supabase 연결 설정 (Secrets에서 안전하게 불러오기)
url: str = st.secrets["https://gmzzgqyyfocucbbegznj.supabase.co"]
key: str = st.secrets["sb_publishable_bifIBDuM3xa2tZ8Kh5GWqQ_D2gY7t4r"]
supabase: Client = create_client(url, key)

# 화면 상단 제목 및 설명
st.title("나만의 독서 기록장 (DB 연동 버전)")
st.write("작성된 기록은 Supabase 클라우드 데이터베이스에 안전하게 저장됩니다.")

st.subheader("1. 독서 기록 입력")

# 입력 컴포넌트 구성
title = st.text_input("책 제목")
author = st.text_input("저자")
read_date = st.date_input("완독 날짜", datetime.date.today())
rating = st.selectbox("별점 (1~5점)", [1, 2, 3, 4, 5])
memo = st.text_area("한 줄 감상 또는 메모")

# 기록 저장 로직
if st.button("기록 추가하기"):
    if not title.strip() or not author.strip():
        st.error("책 제목과 저자는 반드시 입력해야 합니다.")
    else:
        try:
            # Supabase 'books' 테이블에 데이터 삽입 (Insert)
            data = {
                "title": title,
                "author": author,
                "read_date": str(read_date),
                "rating": rating,
                "memo": memo
            }
            response = supabase.table("books").insert(data).execute()

            # 성공 메시지 출력 및 화면 새로고침
            st.success(f"'{title}' 기록이 데이터베이스에 저장되었습니다.")
            st.rerun()
        except Exception as e:
            st.error(f"데이터 저장 중 오류가 발생했습니다: {e}")

st.write("---")

st.subheader("2. 독서 기록 목록 (실시간 DB 연동)")

try:
    # Supabase 'books' 테이블에서 모든 데이터 가져오기 (Select)
    # 최신 기록이 위로 오도록 생성 시간(created_at) 기준 내림차순 정렬
    response = supabase.table("books").select("*").order("created_at", desc=True).execute()
    records = response.data

    if records:
        for rec in records:
            # DB에서 가져온 데이터를 카드 형태로 표시
            st.info(f"**{rec['title']}** (저자: {rec['author']})\n\n"
                    f"- 읽은 날짜: {rec['read_date']}\n"
                    f"- 별점: {rec['rating']}/5\n"
                    f"- 메모: {rec['memo']}")
    else:
        st.write("아직 저장된 독서 기록이 없습니다.")

except Exception as e:
    st.error(f"데이터를 불러오는 중 오류가 발생했습니다: {e}")
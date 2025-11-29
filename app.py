import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="무해한 소비에 관한 설문조사", layout="centered")

st.title("무해한 소비에 관한 설문조사")
st.write(
    """
무해한 소비란, **나에게·사회에·환경에·타인에게 해를 끼치지 않는 소비**를 의미합니다.  
예) 친환경, 윤리적, 소소한 기쁨을 주는, 편안한 제품/브랜드/점포의 소비
"""
)

st.markdown("---")

# Likert(1~7) 질문 목록 정의
likert_sections = [
    {
        "title": "2. 해당 제품/서비스/브랜드에 대한 인식 ①",
        "description": "그 제품/서비스/브랜드 소비와 관련해서 다음 문항에 대해 귀하의 의견을 표시해 주세요. (1=전혀 아니다, 7=정말 그렇다, 4=보통)",
        "prefix": "s2_q",
        "questions": [
            "1. 안전하다.",
            "2. 편안하다.",
            "3. 포근하다.",
            "4. 심리적 안정을 느낀다.",
            "5. 위험이 없다.",
            "6. 해롭지 않다.",
            "7. 피해를 주지 않는다.",
            "8. 혐오스럽지 않다.",
            "9. 지나치게 자극적이지 않다.",
            "10. 너무 열정적이지 않다.",
            "11. 치열하게 경쟁적이지 않다.",
            "12. 억세고 강하지 않다.",
            "13. 기분이 좋다.",
            "14. 즐겁다.",
            "15. 작은 위로가 있다.",
            "16. 긍정적인 경험을 한다.",
            "17. 유익하다.",
            "18. 도움이 된다.",
            "19. 소소한 행복감을 느낀다.",
            "20. 만족감을 느낀다.",
        ],
    },
    {
        "title": "3. 해당 제품/서비스/브랜드에 대한 인식 ② (감정·힐링·신뢰감 등)",
        "description": "그 제품/서비스/브랜드는 귀하에게 다음과 같은 것을 주나요? (1=전혀 아니다, 7=정말 그렇다)",
        "prefix": "s3_q",
        "questions": [
            "21. 자부심을 준다.",
            "22. 자랑스럽다는 느낌을 준다.",
            "23. 뿌듯함을 준다.",
            "24. 힐링을 준다.",
            "25. 뭔가 치유함을 준다.",
            "26. 위안과 위로감을 준다.",
            "27. 안정감을 준다.",
            "28. 불안감을 없애준다.",
            "29. 스트레스를 감소시켜 준다.",
            "30. 신뢰감을 준다.",
            "31. 믿음을 준다.",
            "32. 진정성의 느낌을 준다.",
            "33. 친밀감을 준다.",
            "34. 친구라는 느낌을 준다.",
            "35. 가까운 사이라는 느낌을 준다.",
        ],
    },
    {
        "title": "4. 계속 이용(소비) 의향",
        "description": "귀하께서는 이 제품/서비스/브랜드를 계속 이용(소비)할 의향이 있으신가요? (1=전혀 아니다, 7=정말 그렇다)",
        "prefix": "s4_q",
        "questions": [
            "36. 이것을 계속 이용할 것이다.",
            "37. 별일이 없는 한 계속 사용할 것 같다.",
            "38. 계속 이용하는 것이 어렵지 않다.",
            "39. 필요하다면 남들에게도 권하고 싶다.",
            "40. 남들에게도 이것을 추천할 의향이 있다.",
            "41. 남들에게도 이것을 알려주고 싶다.",
        ],
    },
    {
        "title": "5. 전반적인 삶에 대한 의견",
        "description": "귀하의 전반적인 삶에 대해서 다음의 의견을 표시해 주십시오. (1=전혀 그렇지 않다, 7=정말 그렇다)",
        "prefix": "s5_q",
        "questions": [
            "42. 전반적으로 현재의 삶에 대해 만족한다.",
            "43. 나는 대체로 만족과 행복감을 느낀다.",
            "44. 나는 불안과 스트레스가 그리 많지 않다.",
            "45. 나는 성장하고 발전하고 있다고 느낀다.",
        ],
    },
    {
        "title": "6. 기업에 대한 생각",
        "description": "기업에 대한 귀하의 평소 생각을 번호에 표시해 주십시오. (1=전혀 아니다, 7=정말 그렇다)",
        "prefix": "s6_q",
        "questions": [
            "46. 기업은 사회와 환경을 생각해야 하고, 유해한 기업활동을 해서는 안 된다.",
            "47. 영리를 추구하는 기업이라도 양심과 도덕을 가지고 올바르게 기업활동을 해야 한다.",
            "48. 기업은 싸고 품질 좋은 제품만 만들면 되지, 윤리와 도덕성을 요구해서는 안 된다.",
        ],
    },
]

LIKERT_SCALE = [1, 2, 3, 4, 5, 6, 7]

CSV_PATH = "responses.csv"

with st.form("survey_form"):
    st.header("1. 무해한 소비 경험")

    q1_text = st.text_area(
        "1) 귀하께서 무해한 소비를 하시는 것은 무엇인지 자유롭게 모두 적어주세요.",
    )

    q2_percent = st.number_input(
        "0) 귀하의 전체 소비를 100으로 보았을 때, 무해한 소비가 차지하는 비중은 몇 %입니까?",
        min_value=0,
        max_value=100,
        step=1,
    )

    responses = {
        "q1_text": q1_text,
        "q2_percent": q2_percent,
    }

    st.markdown("---")

    for sec in likert_sections:
        st.header(sec["title"])
        st.caption(sec["description"])

        for i, qtext in enumerate(sec["questions"], start=1):
            key = f"{sec['prefix']}{i}"
            responses[key] = st.radio(
                qtext,
                LIKERT_SCALE,
                horizontal=True,
                key=key,
            )
        st.markdown("---")

    st.header("7. 인구통계")

    gender = st.radio(
        "49) 귀하의 성별은?",
        options=["남", "여", "응답하고 싶지 않음"],
    )

    age = st.number_input(
        "50) 귀하의 연령은? (만 나이 기준)",
        min_value=10,
        max_value=120,
        step=1,
    )

    responses["gender"] = gender
    responses["age"] = age

    submitted = st.form_submit_button("제출하기")

if submitted:
    responses["_submitted_at"] = datetime.now().isoformat()

    if os.path.exists(CSV_PATH):
        df = pd.read_csv(CSV_PATH)
        df = pd.concat([df, pd.DataFrame([responses])], ignore_index=True)
    else:
        df = pd.DataFrame([responses])

    df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")

    st.success("응답이 저장되었습니다!")

    st.subheader("현재까지 누적 응답 미리보기")
    st.dataframe(df.tail(10))

    csv = df.to_csv(index=False, encoding="utf-8-sig")
    st.download_button(
        "전체 응답 CSV 다운로드",
        csv,
        file_name="responses.csv",
        mime="text/csv",
    )

# -*- coding: utf-8 -*-
import json
from io import StringIO
from typing import Dict, List

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Калькулятор тонзиллогенной артропатии", page_icon="🧮", layout="centered")

# ---------------- Правила (без пересечений) ----------------
QUESTIONS = [
    {"group": "Анкета", "key": "angina", "label": "Ангины в анамнезе", "score": {"Да": 2, "Нет": 0}},
    {"group": "Анкета", "key": "pta", "label": "Паратонзиллярные абсцессы в анамнезе", "score": {"Да": 2, "Нет": 0}},
    {"group": "Анкета", "key": "intox", "label": "Признаки общей интоксикации", "score": {"Да": 2, "Нет": 0}},
    {"group": "Анкета", "key": "subfeb", "label": "Субфебрильная температура", "score": {"Да": 2, "Нет": 0}},
    {"group": "Анкета", "key": "joint_on_angina", "label": "Боль в суставах появляется/усиливается на фоне ангины", "score": {"Да": 2, "Нет": 0}},
    {"group": "Анкета", "key": "morning_stiffness", "label": "Утренняя скованность в суставах > 30 минут", "score": {"Да": 0, "Нет": 2}},
    {"group": "Рентгенологическая картина", "key": "xr_path", "label": "Патологические изменения на рентгенограмме болезненных суставов", "score": {"Да": 0, "Нет": 2}},
    {"group": "Лабораторная диагностика", "key": "aslo", "label": "Повышение АСЛ-О", "score": {"Да": 1, "Нет": 0}},
    {"group": "Лабораторная диагностика", "key": "anf_hep2", "label": "Повышение АНФ на HEp-2 линии", "score": {"Да": 0, "Нет": 1}},
    {"group": "Лабораторная диагностика", "key": "rf", "label": "Повышение РФ", "score": {"Да": 0, "Нет": 1}},
    {"group": "Лабораторная диагностика", "key": "accp", "label": "Повышение АЦЦП", "score": {"Да": 0, "Нет": 1}},
]
MAX_SCORE = 18


def interpret(total: int):
    if total > 10:
        return "Большая вероятность тонзиллогенной артропатии", "#A80000"
    if 5 <= total <= 10:
        return "Сомнительно", "#FFD966"
    return "Другие артропатии", "#00B050"


def tag(text: str, color: str):
    return (
        '<div style="display:inline-block;'
        'background:' + color + '22;'
        'border:1px solid ' + color + '66;'
        'color:' + color + ';'
        'padding:4px 10px;border-radius:9999px;font-weight:600">'
        + text +
        '</div>'
    )


def clear_all():
    # Удаляем ВСЕ ключи радиокнопок и вспомогательные флаги
    to_delete = [k for k in st.session_state.keys() if k.startswith("radio_")]
    to_delete += ["_show_result", "_rows", "_total", "_category_text", "_category_color"]
    for k in to_delete:
        try:
            del st.session_state[k]
        except KeyError:
            pass


st.markdown('<h1 style="text-align:center">🧮 Калькулятор тонзиллогенной артропатии</h1>', unsafe_allow_html=True)
st.caption("Выберите ответы «Да/Нет», нажмите «Рассчитать». Максимум 18 баллов.")

# ---- Форма только для ввода + кнопка Рассчитать
with st.form("calc_form", border=True):
    groups: Dict[str, List[dict]] = {}
    for q in QUESTIONS:
        groups.setdefault(q["group"], []).append(q)

    answers: Dict[str, str] = {}
    for group_name, items in groups.items():
        st.subheader(group_name)
        for q in items:
            c1, c2 = st.columns([2.5, 1])
            with c1:
                st.write(q["label"])
            with c2:
                # ВАЖНО: index=None и уникальный key
                answers[q["key"]] = st.radio(
                    label=q["label"],
                    options=["Да", "Нет"],
                    index=None,
                    horizontal=True,
                    key=f"radio_{q['key']}",
                    label_visibility="collapsed",
                )
    submitted = st.form_submit_button("📎 Рассчитать", use_container_width=True)

# ---- Кнопка Очистить ВНЕ формы (чтобы сбрасывать её состояние)
col1, col2 = st.columns([1, 1])
with col2:
    if st.button("Очистить", use_container_width=True):
        clear_all()
        st.rerun()

if submitted:
    # Считаем
    rows = []
    total = 0
    for q in QUESTIONS:
        ans = st.session_state.get(f"radio_{q['key']}")  # берём из стейта
        pts = 0 if ans is None else q["score"][ans]
        total += pts
        rows.append({"Пункт": q["label"], "Ответ": ans if ans else "—", "Баллы": pts})

    cat_text, color = interpret(total)
    st.session_state["_show_result"] = True
    st.session_state["_rows"] = rows
    st.session_state["_total"] = total
    st.session_state["_category_text"] = cat_text
    st.session_state["_category_color"] = color

# ---- Рендер результата (если есть)
if st.session_state.get("_show_result"):
    total = st.session_state["_total"]
    cat_text = st.session_state["_category_text"]
    color = st.session_state["_category_color"]
    progress_pct = round((total / MAX_SCORE) * 100)

    html = (
        '<div style="margin-top:8px;padding:16px;border:1px solid ' + color + '66;border-radius:12px;">'
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">'
        '<div style="font-size:20px;"><b>Итог: ' + str(total) + ' / ' + str(MAX_SCORE) + '</b></div>'
        + tag(cat_text, color) +
        '</div>'
        '<div style="height:10px;background:#1f2733;border-radius:9999px;overflow:hidden;margin-top:10px;">'
        '<span style="display:block;height:100%;width:' + str(progress_pct) + '%;'
        'background:linear-gradient(90deg,#3b82f6,#7c3aed)"></span>'
        '</div>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)

    # Таблица
    df = pd.DataFrame(st.session_state["_rows"])
    st.markdown("### Детализация по пунктам")
    st.dataframe(df, hide_index=True, use_container_width=True)

    # CSV (с финальной строкой ИТОГО)
    df_csv = df.copy()
    total_row = {"Пункт": "ИТОГО", "Ответ": cat_text, "Баллы": total}
    df_csv = pd.concat([df_csv, pd.DataFrame([total_row])], ignore_index=True)

    csv_buf = StringIO()
    df_csv.to_csv(csv_buf, index=False)
    st.download_button(
        "Скачать CSV (для Excel)",
        data=csv_buf.getvalue().encode("utf-8-sig"),
        file_name="tonsillo_result.csv",
        mime="text/csv",
        use_container_width=True,
    )

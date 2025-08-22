

import os
from typing import List
from models import Transaction

def _make_prompt(transactions: List[Transaction]) -> str:
    if not transactions:
        return "Нет транзакций за выбранный период."
    total_in = sum(t.amount for t in transactions if t.to_user_id == transactions[0].to_user_id)
    total_out = sum(t.amount for t in transactions if t.from_user_id == transactions[0].from_user_id)
    largest = max(transactions, key=lambda t: t.amount)
    categories = {}
    for t in transactions:
        if t.category:
            categories[t.category] = categories.get(t.category, 0) + t.amount
    top_categories = sorted(categories.items(), key=lambda x: x[1], reverse=True)[:2]
    prompt = (
        f"Сформируй короткий отчёт (2-5 пунктов) по транзакциям пользователя. "
        f"Всего поступлений: {total_in}. Всего расходов: {total_out}. "
        f"Топ категории: {top_categories}. Крупная операция: {largest.amount} руб."
    )
    return prompt

def generate_report(transactions: List[Transaction]):
    api_key = os.getenv("GEMINI_API_KEY")
    prompt = _make_prompt(transactions)
    if not api_key:
        # Мок-ответ
        return {"summary": prompt, "details": [prompt]}
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return {"summary": response.text, "details": [response.text]}
    except Exception as e:
        return {"summary": f"Ошибка LLM: {e}", "details": [prompt]}

from gemini.client import get_model

def procesar_nota(db, job):
    summary_id = job['id']
    note_id = job['note_id']
    objective = job['target_objective'] or ''

    try:
        db.table("summaries").update({"status": "processing"}).eq("id", summary_id).execute()
        db.table("notes").update({"ai_summary_status": "processing"}).eq("id", note_id).execute()

        result = db.table("notes").select("content, focus_prompt").eq("id", note_id).single().execute()
        note = result.data
        content = note.get("content") or ''
        focus = note.get("focus_prompt") or objective or "Genera un resumen claro y conciso."

        client = get_model()
        prompt = f"""Eres un asistente que resume notas personales.

Enfoque: {focus}

Nota:
{content}

Genera un resumen claro, estructurado y en español. Máximo 200 palabras."""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        summary_text = response.text

        db.table("summaries").update({
            "status": "completed",
            "content": summary_text
        }).eq("id", summary_id).execute()

        db.table("notes").update({"ai_summary_status": "idle"}).eq("id", note_id).execute()

        print(f"✅ Summary {summary_id} completado")

    except Exception as e:
        print(f"❌ Error en summary {summary_id}: {e}")
        db.table("summaries").update({"status": "failed"}).eq("id", summary_id).execute()
        db.table("notes").update({"ai_summary_status": "idle"}).eq("id", note_id).execute()

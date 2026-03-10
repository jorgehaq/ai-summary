import time
from db.postgres import get_client
from tasks.fase1 import procesar_nota

def poll():
    db = get_client()
    print("🔄 Motor AI iniciado — polling cada 5 segundos...")

    while True:
        # Buscar summaries pendientes
        result = db.table("summaries") \
            .select("id, note_id, target_objective") \
            .eq("status", "pending") \
            .execute()

        jobs = result.data or []

        if jobs:
            print(f"📋 {len(jobs)} job(s) encontrados")
            for job in jobs:
                print(f"⚙️  Procesando summary {job['id']} para nota {job['note_id']}")
                procesar_nota(db, job)
        else:
            print("😴 Sin jobs pendientes...")

        time.sleep(5)

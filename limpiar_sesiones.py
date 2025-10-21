# Script para limpiar todas las sesiones
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Sistema_traspasosyinventario.settings')
django.setup()

from django.contrib.sessions.models import Session

def limpiar_sesiones():
    print("🧹 Limpiando todas las sesiones activas...")
    count = Session.objects.all().count()
    Session.objects.all().delete()
    print(f"✅ Se eliminaron {count} sesiones")

if __name__ == "__main__":
    limpiar_sesiones()
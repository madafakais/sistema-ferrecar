# Script para crear usuarios iniciales
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Sistema_traspasosyinventario.settings')
django.setup()

from django.contrib.auth.models import User
from ferrecar.models import PerfilUsuario, Sucursal

def crear_usuarios():
    print("🏢 Creando usuarios del sistema Ferrecar...")
    
    # Crear o obtener sucursal principal
    sucursal_principal, _ = Sucursal.objects.get_or_create(  # type: ignore
        nombre="Sucursal Principal",
        defaults={'direccion': 'Av. Principal 123, Santiago'}
    )
    
    # 1. ADMINISTRADOR
    if not User.objects.filter(username='admin').exists():
        admin_user = User.objects.create_user(
            username='admin',
            email='admin@ferrecar.cl',
            password='admin1',
            first_name='Administrador',
            last_name='Sistema',
            is_staff=True  # Puede acceder al admin de Django
        )
        
        PerfilUsuario.objects.create(
            user=admin_user,
            rol='admin',
            telefono='+56 9 1234 5678'
        )
        print("✅ Usuario ADMIN creado: admin / admin1")
    else:
        print("ℹ️  Usuario admin ya existe")
    
    # 2. BODEGUERO
    if not User.objects.filter(username='bodeguero').exists():
        bodeguero_user = User.objects.create_user(
            username='bodeguero',
            email='bodeguero@ferrecar.cl', 
            password='bodega1',
            first_name='Juan',
            last_name='Pérez'
        )
        
        PerfilUsuario.objects.create(
            user=bodeguero_user,
            rol='bodeguero',
            sucursal=sucursal_principal,
            telefono='+56 9 8765 4321'
        )
        print("✅ Usuario BODEGUERO creado: bodeguero / bodega1")
    else:
        print("ℹ️  Usuario bodeguero ya existe")
    
    # 3. BODEGUERO 2 (Opcional)
    if not User.objects.filter(username='carlos').exists():
        carlos_user = User.objects.create_user(
            username='carlos',
            email='carlos@ferrecar.cl',
            password='carlos123',
            first_name='Carlos',
            last_name='González'
        )
        
        PerfilUsuario.objects.create(
            user=carlos_user,
            rol='bodeguero', 
            sucursal=sucursal_principal,
            telefono='+56 9 5555 5555'
        )
        print("✅ Usuario BODEGUERO 2 creado: carlos / carlos123")
    else:
        print("ℹ️  Usuario carlos ya existe")
    
    print("\n🎯 RESUMEN DE USUARIOS:")
    print("=" * 50)
    for perfil in PerfilUsuario.objects.all():
        print(f"👤 {perfil.user.username} ({perfil.get_rol_display()})")
        print(f"   📧 {perfil.user.email}")
        print(f"   🏢 {perfil.sucursal or 'Sin sucursal'}")
        print(f"   📱 {perfil.telefono or 'Sin teléfono'}")
        print()

if __name__ == "__main__":
    crear_usuarios()
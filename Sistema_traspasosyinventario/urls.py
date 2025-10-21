
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from ferrecar import views

urlpatterns = [
    # Admin de Django
    path('admin/', admin.site.urls),
    
    # ========== URLS DEL SISTEMA FERRECAR ==========
    
    # ========== AUTENTICACIÓN ==========
    # Login (página principal)
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('recuperar-password/', views.recuperar_password, name='recuperar_password'),
    
    # Reset de contraseña
    path('reset-password/<uidb64>/<token>/', views.password_reset_confirm, name='password_reset_confirm'),
    
    # Dashboard principal
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    # Gestión de usuarios (solo admin)
    path('usuarios/', views.usuarios_view, name='usuarios'),
    
    # Gestión de sucursales
    path('sucursales/', views.sucursales_view, name='sucursales'),
    
    # Catálogo de productos
    path('productos/', views.productos_view, name='productos'),
    
    # Gestión de proveedores
    path('proveedores/', views.proveedores_view, name='proveedores'),
    
    # Gestión de inventario
    path('inventario/', views.inventario_view, name='inventario'),
    
    # Gestión de traspasos/despachos
    path('traspasos/', views.traspasos_view, name='traspasos'),
    
    # Reportes
    path('reportes/', views.reportes_view, name='reportes'),
]

# Configuración para servir archivos estáticos en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

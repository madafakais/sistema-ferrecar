from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
import json
from datetime import datetime

# ========== SISTEMA DE AUTENTICACIÓN ==========

def login_view(request):
    """Vista para login con autenticación real"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if username and password:
            user = authenticate(request, username=username, password=password)
            if user is not None:
                if user.is_active:
                    login(request, user)
                    messages.success(request, f'¡Bienvenido {user.get_full_name() or user.username}!')
                    return redirect('dashboard')
                else:
                    messages.error(request, 'Tu cuenta está desactivada. Contacta al administrador.')
            else:
                messages.error(request, 'Usuario o contraseña incorrectos.')
        else:
            messages.error(request, 'Por favor, completa todos los campos.')
    
    return render(request, 'login.html')

def logout_view(request):
    """Vista para cerrar sesión"""
    logout(request)
    messages.info(request, 'Has cerrado sesión exitosamente.')
    return redirect('login')

@csrf_exempt
def recuperar_password(request):
    """Vista para recuperar contraseña por email"""
    if request.method == 'POST':
        data = json.loads(request.body)
        email = data.get('email')
        
        if not email:
            return JsonResponse({
                'success': False,
                'message': 'Por favor, ingresa tu correo electrónico.'
            })
        
        try:
            # Buscar usuario por email
            user = User.objects.get(email=email)
            
            # Generar token de recuperación
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            # Crear enlace de recuperación
            reset_link = request.build_absolute_uri(
                reverse('password_reset_confirm', kwargs={'uidb64': uid, 'token': token})
            )
            
            # Obtener nombre del usuario
            nombre_usuario = user.get_full_name() or user.username
            
            # Contenido del email
            subject = 'Recuperación de contraseña - Sistema Ferrecar'
            message = f"""Hola {nombre_usuario},

Recibimos una solicitud para restablecer tu contraseña en el Sistema Ferrecar.

Haz clic en el siguiente enlace para crear una nueva contraseña:
{reset_link}

Este enlace expira en 24 horas por seguridad.

Si no solicitaste este cambio, puedes ignorar este mensaje.

---
Sistema de Inventario Ferrecar
Generado automáticamente el {datetime.now().strftime('%d/%m/%Y a las %H:%M')}
"""
            
            # Crear enlace de recuperación
            reset_url = reverse('password_reset_confirm', kwargs={'uidb64': uid, 'token': token})
            
            # OPCIÓN A: Redirección directa (para sistema pequeño)
            return JsonResponse({
                'success': True,
                'redirect': reset_url,
                'message': f'Redirigiendo a cambio de contraseña para {nombre_usuario}...'
            })
            
        except User.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'No existe una cuenta asociada a este correo electrónico.'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': 'Error al procesar la solicitud. Intenta nuevamente.'
            })
    
    return JsonResponse({'success': False, 'message': 'Método no permitido.'})

# ========== VIEWS PROTEGIDAS ==========

@login_required
def dashboard_view(request):
    """Vista para mostrar el dashboard principal"""
    perfil = getattr(request.user, 'perfil', None)
    
    # Obtener nombre completo del usuario
    nombre_usuario = request.user.get_full_name() or request.user.username
    
    context = {
        'user': request.user,
        'perfil': perfil,
        'nombre_usuario': nombre_usuario,
        'es_admin': perfil.es_admin if perfil else False,
        'es_bodeguero': perfil.es_bodeguero if perfil else False,
        'rol_display': perfil.get_rol_display() if perfil else 'Usuario',
        'sucursal': perfil.sucursal if perfil else None,
    }
    return render(request, 'Dashboard.html', context)

@login_required
def usuarios_view(request):
    """Vista para gestión de usuarios"""
    return render(request, 'Gestion_de_usuarios.html')

@login_required
def sucursales_view(request):
    """Vista para gestión de sucursales"""
    return render(request, 'sucursales.html')

@login_required
def productos_view(request):
    """Vista para catálogo de productos"""
    return render(request, 'Producto_catalogo.html')

@login_required
def proveedores_view(request):
    """Vista para gestión de proveedores"""
    return render(request, 'provedores.html')

@login_required
def inventario_view(request):
    """Vista para gestión de inventario"""
    return render(request, 'Inventario.html')

@login_required
def traspasos_view(request):
    """Vista para gestión de traspasos/despachos"""
    return render(request, 'despachos_trapasos.html')

@login_required
def reportes_view(request):
    """Vista para generación de reportes"""
    return render(request, 'reportes.html')

# ========== VISTAS PARA RESET DE CONTRASEÑA ==========

def password_reset_confirm(request, uidb64, token):
    """Vista para confirmar y cambiar contraseña"""
    try:
        # Decodificar el ID del usuario
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    
    # Verificar que el usuario existe y el token es válido
    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')
            
            if not new_password or not confirm_password:
                messages.error(request, 'Por favor, completa todos los campos.')
            elif new_password != confirm_password:
                messages.error(request, 'Las contraseñas no coinciden.')
            elif len(new_password) < 6:
                messages.error(request, 'La contraseña debe tener al menos 6 caracteres.')
            else:
                # Cambiar la contraseña
                user.set_password(new_password)
                user.save()
                
                messages.success(request, 'Contraseña actualizada exitosamente. Ya puedes iniciar sesión.')
                return redirect('login')
        
        # Mostrar formulario de cambio de contraseña
        context = {
            'validlink': True,
            'user': user,
            'uidb64': uidb64,
            'token': token
        }
        return render(request, 'password_reset_form.html', context)
    else:
        # Token inválido o expirado
        messages.error(request, 'El enlace de recuperación es inválido o ha expirado.')
        return redirect('login')

from django.contrib import admin
from .models import (
    Sucursal, FamiliaProducto, Proveedor, Producto,
    Inventario, MovimientoInventario, Traspaso, TraspasoItem, PerfilUsuario
)

@admin.register(Sucursal)
class SucursalAdmin(admin.ModelAdmin):
    list_display = ("nombre", "direccion", "created_at")
    search_fields = ("nombre",)

@admin.register(FamiliaProducto)
class FamiliaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "created_at")
    search_fields = ("nombre",)

@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ("nombre", "rut", "contacto", "created_at")
    search_fields = ("nombre", "rut")

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("sku", "nombre", "familia", "unidad", "created_at")
    list_filter = ("familia",)
    search_fields = ("sku", "nombre")

@admin.register(Inventario)
class InventarioAdmin(admin.ModelAdmin):
    list_display = ("sucursal", "producto", "stock_actual", "stock_minimo", "updated_at")
    list_filter = ("sucursal", "producto__familia")
    search_fields = ("producto__sku", "producto__nombre")

@admin.register(MovimientoInventario)
class MovimientoAdmin(admin.ModelAdmin):
    list_display = ("inventario", "tipo", "cantidad", "created_at", "referencia")
    list_filter = ("tipo", "inventario__sucursal")

class TraspasoItemInline(admin.TabularInline):
    model = TraspasoItem
    extra = 0

@admin.register(Traspaso)
class TraspasoAdmin(admin.ModelAdmin):
    list_display = ("id", "origen", "destino", "estado", "despachado_at", "recibido_at")
    list_filter = ("estado", "origen", "destino")
    inlines = [TraspasoItemInline]


@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ("user", "get_nombre_completo", "rol", "sucursal", "activo", "created_at")
    list_filter = ("rol", "activo", "sucursal")
    search_fields = ("user__username", "user__first_name", "user__last_name", "user__email")
    list_editable = ("activo",)
    
    def get_nombre_completo(self, obj):
        return obj.user.get_full_name() or obj.user.username
    get_nombre_completo.short_description = "Nombre"


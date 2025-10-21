from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
from django.contrib.auth.models import User

# Campos base (timestamps)
class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True

class Sucursal(TimeStampedModel):
    nombre = models.CharField(max_length=100, unique=True)
    direccion = models.CharField(max_length=200, blank=True)
    def __str__(self):
        return f'{self.nombre}'

class FamiliaProducto(TimeStampedModel):
    nombre = models.CharField(max_length=100, unique=True)
    def __str__(self):
        return f'{self.nombre}'

class Proveedor(TimeStampedModel):
    nombre = models.CharField(max_length=150, unique=True)
    rut = models.CharField(max_length=20, blank=True)
    contacto = models.CharField(max_length=150, blank=True)
    def __str__(self):
        return f'{self.nombre}'

class Producto(TimeStampedModel):
    sku = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=150)
    familia = models.ForeignKey(FamiliaProducto, on_delete=models.PROTECT)
    unidad = models.CharField(max_length=20, default="unidad")  # ej: unidad, caja, m2
    descripcion = models.TextField(blank=True)

    class Meta:
        unique_together = [("nombre", "familia")]  # opcional
        indexes = [
            models.Index(fields=["sku"]),
            models.Index(fields=["familia"]),
        ]

    def __str__(self):
        return f"{self.sku} - {self.nombre}"

class Inventario(TimeStampedModel):
    sucursal = models.ForeignKey(Sucursal, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    stock_actual = models.DecimalField(max_digits=12, decimal_places=2,
                                       validators=[MinValueValidator(0)])
    stock_minimo = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        unique_together = [("sucursal", "producto")]
        indexes = [
            models.Index(fields=["sucursal", "producto"]),
        ]

    def __str__(self):
        return f"{self.sucursal} | {self.producto} => {self.stock_actual}"

class MovimientoInventario(TimeStampedModel):
    class Tipo(models.TextChoices):
        IN = "IN", "Ingreso"
        OUT = "OUT", "Salida"
        ADJUST = "ADJ", "Ajuste"
        TRANSFER_OUT = "T_OUT", "Traspaso (salida)"
        TRANSFER_IN = "T_IN", "Traspaso (entrada)"

    inventario = models.ForeignKey(
        Inventario, on_delete=models.PROTECT, related_name="movimientos"
    )
    tipo = models.CharField(max_length=5, choices=Tipo.choices)
    cantidad = models.DecimalField(max_digits=12, decimal_places=2,
                                   validators=[MinValueValidator(0.01)])
    referencia = models.CharField(max_length=100, blank=True)  # ej: N° traspaso
    observaciones = models.TextField(blank=True)

    def __str__(self):
        return f"{dict(self.Tipo.choices).get(self.tipo, self.tipo)} {self.cantidad} -> {self.inventario}"

class Traspaso(TimeStampedModel):
    class Estado(models.TextChoices):
        DRAFT = "DRAFT", "Borrador"
        PENDING = "PENDING", "Pendiente"
        APPROVED = "APPROVED", "Aprobado"
        IN_TRANSIT = "IN_TRANSIT", "En tránsito"
        RECEIVED = "RECEIVED", "Recibido"
        CANCELLED = "CANCELLED", "Cancelado"

    origen = models.ForeignKey(Sucursal, on_delete=models.PROTECT,
                               related_name="traspasos_salida")
    destino = models.ForeignKey(Sucursal, on_delete=models.PROTECT,
                                related_name="traspasos_entrada")
    estado = models.CharField(max_length=12, choices=Estado.choices, default=Estado.DRAFT)
    aprobado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                     on_delete=models.SET_NULL)
    despachado_at = models.DateTimeField(null=True, blank=True)
    recibido_at = models.DateTimeField(null=True, blank=True)
    guia_despacho = models.CharField(max_length=100, blank=True)
    observaciones = models.TextField(blank=True)

    def __str__(self):
        return f"TR-{self.pk} {self.origen} → {self.destino} ({self.estado})"

class TraspasoItem(TimeStampedModel):
    traspaso = models.ForeignKey(Traspaso, on_delete=models.CASCADE, related_name="items")
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.DecimalField(max_digits=12, decimal_places=2,
                                   validators=[MinValueValidator(0.01)])

    class Meta:
        unique_together = [("traspaso", "producto")]
        indexes = [
            models.Index(fields=["traspaso"]),
            models.Index(fields=["producto"]),
        ]

    def __str__(self):
        return f"{self.producto} x {self.cantidad}"


# SISTEMA DE USUARIOS
class PerfilUsuario(TimeStampedModel):
    """Perfil extendido para usuarios del sistema"""
    
    ROLES = [
        ('admin', 'Administrador'),
        ('bodeguero', 'Bodeguero'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    rol = models.CharField(max_length=20, choices=ROLES, default='bodeguero')
    sucursal = models.ForeignKey(Sucursal, on_delete=models.CASCADE, null=True, blank=True,
                                help_text="Sucursal asignada (obligatorio para bodegueros)")
    telefono = models.CharField(max_length=15, blank=True)
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Perfil de Usuario"
        verbose_name_plural = "Perfiles de Usuarios"
        indexes = [
            models.Index(fields=['rol']),
            models.Index(fields=['activo']),
        ]
    
    def __str__(self):
        # Obtener nombre completo o username del usuario relacionado
        nombre = self.user.get_full_name() if hasattr(self.user, 'get_full_name') else self.user.username
        # Obtener display del rol
        rol_display = dict(self.ROLES).get(self.rol, self.rol)
        return f"{nombre} ({rol_display})"
    
    @property
    def es_admin(self):
        return self.rol == 'admin'
    
    @property 
    def es_bodeguero(self):
        return self.rol == 'bodeguero'

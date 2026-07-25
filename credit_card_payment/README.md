# Módulo Credit Card Payment Extension para Odoo 19

Módulo para gestionar pagos con tarjeta de crédito en Odoo 19, incluyendo campos específicos como lote, número de cupón, fecha de acreditación y gestión de gastos/retenciones en pagos por lote.

## Características

### 1. Checkbox en Diarios (Journals)
- Casilla de verificación "Es Tarjeta de Crédito" en la configuración del diario
- Visible solo para diarios de tipo banco, efectivo o tarjeta de crédito (tipo nativo `credit` de Odoo 19)
- Permite marcar manualmente qué diarios son para pagos con tarjeta de crédito

### 2. Campos Adicionales en Pagos Individuales
Cuando el diario está marcado como tarjeta de crédito, se muestran:
- **Lote**: Número de lote del pago
- **Número de Cupón**: Identificador único del cupón
- **Fecha de Acreditación Probable**: Fecha estimada de acreditación del pago

### 3. Gestión de Gastos y Retenciones en Batch Payments
Para pagos por lote con diarios de tarjeta de crédito:
- Solapa adicional "Gastos y Retenciones"
- Lista editable de gastos por cupón con:
  - Pago asociado y número de cupón
  - Tipo de gasto (Comisión, Retención, Impuesto, Otro)
  - Descripción
  - Porcentaje y monto
  - Notas adicionales
- Cálculo automático de totales:
  - Total de gastos y retenciones
  - Monto neto después de gastos

## Instalación

1. Copiar el módulo `credit_card_payment` en el directorio de addons de Odoo
2. Actualizar la lista de aplicaciones: `Aplicaciones > Actualizar lista de aplicaciones`
3. Buscar "Credit Card Payment Extension"
4. Hacer clic en "Instalar"

## Configuración

### Configurar un Diario como Tarjeta de Crédito

1. Ir a `Contabilidad > Configuración > Diarios`
2. Seleccionar el diario a configurar
3. Marcar la casilla "Es Tarjeta de Crédito"
4. Guardar

## Uso

### Crear Pago con Tarjeta de Crédito

1. Ir a `Contabilidad > Clientes > Pagos` o `Contabilidad > Proveedores > Pagos`
2. Crear nuevo pago
3. Seleccionar un diario marcado como tarjeta de crédito
4. Completar los campos específicos:
   - Lote
   - Número de Cupón
   - Fecha de Acreditación Probable
5. Registrar el pago

### Gestionar Gastos en Batch Payments

1. Ir a `Contabilidad > Clientes > Pagos por Lote` (o Proveedores)
2. Crear o abrir un pago por lote que incluya pagos con tarjeta de crédito
3. Ir a la solapa "Gastos y Retenciones"
4. Agregar líneas de gastos:
   - Seleccionar el pago
   - Elegir tipo de gasto
   - Ingresar descripción
   - Especificar porcentaje (opcional - calculará el monto automáticamente)
   - O ingresar monto directamente
5. Los totales se actualizarán automáticamente

## Estructura del Módulo

```
credit_card_payment/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── account_journal.py          # Extiende diarios con checkbox
│   ├── account_payment.py          # Agrega campos de tarjeta
│   ├── account_batch_payment.py    # Gestión de batch payments
│   └── credit_card_expense.py      # Modelo de gastos/retenciones
├── views/
│   ├── account_journal_views.xml
│   ├── account_payment_views.xml
│   └── account_batch_payment_views.xml
└── security/
    └── ir.model.access.csv
```

## Dependencias

- `account`: Módulo de contabilidad de Odoo
- `account_batch_payment`: Módulo de pagos por lote

## Versión

- Odoo 19.0
- Versión del módulo: 19.0.1.0.0

## Licencia

LGPL-3

## Soporte

Para soporte o consultas, contactar a [tu email o información de contacto]

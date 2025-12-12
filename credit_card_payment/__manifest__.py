# -*- coding: utf-8 -*-
{
    'name': 'Credit Card Payment Extension',
    'version': '18.0.1.0.6',
    'category': 'Accounting',
    'summary': 'Gestión de pagos con tarjeta de crédito: lote, cupón y gastos/retenciones',
    'description': """
        Módulo para gestión de pagos con tarjeta de crédito
        =====================================================
        
        Características:
        * Checkbox en diarios para marcar como tarjeta de crédito
        * Campos adicionales en pagos: lote, número de cupón, fecha de acreditación
        * Gestión de gastos y retenciones por cupón en batch payments
        * Vista específica para diarios de tipo tarjeta de crédito
    """,
    'author': 'Tu Nombre',
    'website': 'https://www.tuempresa.com',
    'depends': ['account', 'account_batch_payment', 'account_payment_pro', 'account_batch_payment_ux', 'l10n_ar_tax'],
    'data': [
        'security/ir.model.access.csv',
        'views/account_journal_views.xml',
        'views/account_payment_views.xml',
        'views/account_batch_payment_views.xml',
        'views/account_payment_register_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}

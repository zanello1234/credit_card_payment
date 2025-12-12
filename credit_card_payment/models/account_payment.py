# -*- coding: utf-8 -*-
from odoo import models, fields, api


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    # Campos específicos para tarjetas de crédito
    cc_batch_number = fields.Char(
        string='Lote',
        help='Número de lote para pagos con tarjeta de crédito'
    )
    cc_coupon_number = fields.Char(
        string='Número de Cupón',
        help='Número de cupón para pagos con tarjeta de crédito'
    )
    cc_accreditation_date = fields.Date(
        string='Fecha de Acreditación Probable',
        help='Fecha probable de acreditación del pago con tarjeta de crédito'
    )
    
    # Campo computado para determinar si el diario es de tipo tarjeta de crédito
    is_credit_card_journal = fields.Boolean(
        string='Es Diario de Tarjeta de Crédito',
        related='journal_id.is_credit_card',
        store=True
    )

    cc_is_settled = fields.Boolean(
        string='Liquidado',
        default=False,
        copy=False,
        help='Indica si el cupón ha sido liquidado en un lote de pagos.'
    )


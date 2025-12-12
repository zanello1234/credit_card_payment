# -*- coding: utf-8 -*-
from odoo import models, fields


class AccountJournal(models.Model):
    _inherit = 'account.journal'

    is_credit_card = fields.Boolean(
        string='Es Tarjeta de Crédito',
        help='Marque esta casilla si este diario es para pagos con tarjeta de crédito',
        default=False
    )

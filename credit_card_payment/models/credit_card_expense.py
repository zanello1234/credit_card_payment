# -*- coding: utf-8 -*-
from odoo import models, fields, api


class CreditCardExpense(models.Model):
    _name = 'credit.card.expense'
    _description = 'Gastos y Retenciones de Tarjeta de Crédito'
    _order = 'batch_payment_id, payment_id, sequence'

    sequence = fields.Integer(string='Secuencia', default=10)
    
    batch_payment_id = fields.Many2one(
        'account.batch.payment',
        string='Pago por Lote',
        required=True,
        ondelete='cascade'
    )
    
    payment_id = fields.Many2one(
        'account.payment',
        string='Pago'
    )
    
    cc_coupon_number = fields.Char(
        related='payment_id.cc_coupon_number',
        string='Número de Cupón',
        readonly=True
    )
    
    expense_type = fields.Selection([
        ('commission', 'Comisión'),
        ('retention', 'Retención'),
        ('tax', 'Impuesto'),
        ('other', 'Otro')
    ], string='Tipo de Gasto', required=True, default='commission')
    
    description = fields.Char(
        string='Descripción',
        required=True
    )
    
    amount = fields.Monetary(
        string='Monto',
        required=True,
        currency_field='currency_id'
    )
    
    account_id = fields.Many2one(
        'account.account',
        string='Cuenta de Gasto/Retención',
        required=True,
        domain="[('deprecated', '=', False)]"
    )

    tax_id = fields.Many2one(
        'account.tax',
        string='Impuesto de Retención'
    )

    partner_id = fields.Many2one(
        'res.partner',
        string='Agente de Retención'
    )
    
    percentage = fields.Float(
        string='Porcentaje (%)',
        digits=(5, 2),
        help='Porcentaje aplicado sobre el monto del pago'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Moneda',
        related='batch_payment_id.currency_id',
        readonly=True
    )
    
    notes = fields.Text(string='Notas')
    
    @api.onchange('expense_type')
    def _onchange_expense_type(self):
        """Filtra los impuestos según el tipo de gasto."""
        domain = []
        if self.expense_type == 'tax':
            domain = [('type_tax_use', '=', 'sale')]
        elif self.expense_type == 'retention':
            domain = [('type_tax_use', '=', 'none'), ('l10n_ar_withholding_payment_type', '=', 'customer')]
        
        return {'domain': {'tax_id': domain}}

    @api.onchange('payment_id', 'percentage')
    def _onchange_compute_amount_from_percentage(self):
        """Calcula el monto basado en el porcentaje y el monto del pago."""
        for expense in self:
            if expense.payment_id and expense.percentage:
                expense.amount = expense.payment_id.amount * (expense.percentage / 100)

    @api.onchange('tax_id')
    def _onchange_tax_id(self):
        """Establece la cuenta basada en el impuesto seleccionado."""
        for expense in self:
            if expense.tax_id:
                # Intentar obtener la cuenta de repartition lines (para compras/gastos)
                repartition_lines = expense.tax_id.invoice_repartition_line_ids.filtered(
                    lambda l: l.repartition_type == 'tax' and l.account_id
                )
                if repartition_lines:
                    expense.account_id = repartition_lines[0].account_id

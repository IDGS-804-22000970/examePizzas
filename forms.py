from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SelectField, SelectMultipleField, DateField, validators

class ClienteForm(FlaskForm):
    nombre = StringField('Nombre completo', [
        validators.DataRequired(message='El nombre es requerido'),
        validators.Length(min=3, max=100, message='Mínimo 3 caracteres')
    ])
    direccion = StringField('Dirección', [
        validators.DataRequired(message='La dirección es requerida')
    ])
    telefono = StringField('Teléfono', [
        validators.DataRequired(message='El teléfono es requerido')
    ])
    fecha = DateField('Fecha', [
        validators.DataRequired(message='La fecha es requerida')
    ])

class PizzaForm(FlaskForm):
    tamano = SelectField('Tamaño', choices=[
        ('', 'Selecciona tamaño'),
        ('Chica', 'Chica $40'),
        ('Mediana', 'Mediana $80'),
        ('Grande', 'Grande $120')
    ], validators=[validators.DataRequired(message='Selecciona un tamaño')])
    
    ingredientes = SelectMultipleField('Ingredientes', choices=[
        ('Jamon', 'Jamón $10'),
        ('Piña', 'Piña $10'),
        ('Champiñones', 'Champiñones $10')
    ])
    
    cantidad = IntegerField('Número de pizzas', [
        validators.DataRequired(message='Ingresa la cantidad'),
        validators.NumberRange(min=1, message='Mínimo 1 pizza')
    ])

class ConsultaForm(FlaskForm):
    valor = StringField('Buscar', [
        validators.DataRequired(message='Ingresa un valor')
    ])
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import AdoptionRequest, Animal, Species, VolunteerRequest


class BootstrapMixin:
    """Додає класи Bootstrap до віджетів форми."""

    def _style(self):
        for field in self.fields.values():
            w = field.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs['class'] = 'form-check-input'
            elif isinstance(w, forms.Select):
                w.attrs['class'] = 'form-select'
            else:
                w.attrs['class'] = 'form-control'


class AnimalFilterForm(BootstrapMixin, forms.Form):
    species = forms.ModelChoiceField(Species.objects.all(), required=False,
                                     empty_label='Усі види', label='Вид')
    sex = forms.ChoiceField(choices=[('', 'Будь-яка')] + list(Animal.Sex.choices),
                            required=False, label='Стать')
    max_age = forms.IntegerField(min_value=0, required=False, label='Вік до (міс.)')
    q = forms.CharField(required=False, label='Пошук', max_length=80,
                        widget=forms.TextInput(attrs={'placeholder': 'Кличка або порода'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()


class AdoptionRequestForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = AdoptionRequest
        fields = ['phone', 'message']
        widgets = {
            'phone': forms.TextInput(attrs={
                'placeholder': '+380501234567',
                'pattern': r'^\+?\d{10,13}$',
                'title': 'Формат: +380501234567 (10–13 цифр)',
            }),
            'message': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Розкажіть, чому хочете взяти тварину та які у вас умови утримання',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()


class VolunteerRequestForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = VolunteerRequest
        fields = ['direction', 'phone', 'comment']
        widgets = {
            'phone': forms.TextInput(attrs={
                'placeholder': '+380501234567',
                'pattern': r'^\+?\d{10,13}$',
                'title': 'Формат: +380501234567 (10–13 цифр)',
            }),
            'comment': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()


class RegisterForm(BootstrapMixin, UserCreationForm):
    email = forms.EmailField(label='Електронна пошта', required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']
        labels = {'username': 'Логін', 'first_name': "Ім'я", 'last_name': 'Прізвище'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].label = 'Пароль'
        self.fields['password2'].label = 'Підтвердження пароля'
        self._style()

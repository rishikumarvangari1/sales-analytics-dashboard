
from django import forms
from django.core.exceptions import ValidationError


class UploadFileForm(forms.Form):
    file = forms.FileField(
        label="Choose a CSV file",
        help_text="CSV files only. Maximum size: 10 MB.",
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control',
            'accept': '.csv,text/csv'
        })
    )

    def clean_file(self):
        uploaded_file = self.cleaned_data['file']

        if not uploaded_file.name.lower().endswith('.csv'):
            raise ValidationError(
                "Only CSV files are allowed."
            )

        if uploaded_file.size == 0:
            raise ValidationError(
                "The uploaded file is empty."
            )

        if uploaded_file.size > 10 * 1024 * 1024:
            raise ValidationError(
                "File size must not exceed 10 MB."
            )

        return uploaded_file


class FilterForm(forms.Form):
    start = forms.DateField(
        required=False,
        label="From",
        input_formats=['%Y-%m-%d'],
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        }),
    )

    end = forms.DateField(
        required=False,
        label="To",
        input_formats=['%Y-%m-%d'],
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        }),
    )

    region = forms.CharField(
        required=False,
        strip=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'All Regions'
        }),
    )

    category = forms.CharField(
        required=False,
        strip=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'All Categories'
        }),
    )

    def clean(self):
        cleaned_data = super().clean()

        start = cleaned_data.get('start')
        end = cleaned_data.get('end')

        if start and end and start > end:
            raise ValidationError(
                "The start date cannot be later than the end date."
            )

        return cleaned_data


class DashboardPresetForm(forms.Form):
    preset = forms.ChoiceField(
        choices=[
            ("7", "Last 7 days"),
            ("30", "Last 30 days"),
            ("90", "Last 90 days"),
            ("year", "This year"),
        ],
        required=False,
    )

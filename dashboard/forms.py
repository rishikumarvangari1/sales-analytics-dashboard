from django import forms


class UploadFileForm(forms.Form):
    file = forms.FileField(label="Choose a CSV file")

class FilterForm(forms.Form):
    start = forms.DateField(
        required=False, label="From",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
    )
    end = forms.DateField(
        required=False, label="To",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
    )
    region = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'All Regions'}),
    )
    category = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'All Categories'}),
    )
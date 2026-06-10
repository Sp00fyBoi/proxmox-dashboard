from django import forms

class VMCreateForm(forms.Form):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={
        "class": "form-control",
        "placeholder": "VM Name"
    }))
    vmid = forms.IntegerField(widget=forms.NumberInput(attrs={
        "class": "form-control",
        "placeholder": "VM ID"
    }))
    memory = forms.IntegerField(initial=1024, widget=forms.NumberInput(attrs={
        "class": "form-control",
        "placeholder": "RAM in MB"
    }))
    cores = forms.IntegerField(initial=1, widget=forms.NumberInput(attrs={
        "class": "form-control",
        "placeholder": "CPU Cores"
    }))
    disk_size = forms.IntegerField(initial=10, widget=forms.NumberInput(attrs={
        "class": "form-control",
        "placeholder": "Disk size in GB"
    }))
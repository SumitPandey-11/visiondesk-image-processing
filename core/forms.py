import math
from django import forms
from django.conf import settings


class DetectionForm(forms.Form):
    confidence = forms.FloatField(min_value=0.1, max_value=1.0, initial=0.5)

    def clean_confidence(self):
        value = self.cleaned_data['confidence']
        if not math.isfinite(value):
            raise forms.ValidationError('Enter a valid confidence threshold.')
        return value


class ProcessingForm(forms.Form):
    grayscale = forms.BooleanField(required=False)
    brightness = forms.IntegerField(min_value=0, max_value=200)
    contrast = forms.IntegerField(min_value=0, max_value=200)
    width = forms.IntegerField(min_value=1, max_value=20000)
    height = forms.IntegerField(min_value=1, max_value=20000)
    aspect = forms.BooleanField(required=False)
    rotation = forms.FloatField(min_value=-360, max_value=360)
    blur = forms.IntegerField(min_value=0, max_value=10)
    edge = forms.BooleanField(required=False)

    def clean(self):
        data = super().clean()
        if data.get('width', 0) * data.get('height', 0) > settings.MAX_IMAGE_PIXELS:
            raise forms.ValidationError('Output must not exceed 20 megapixels.')
        if 'rotation' in data and not math.isfinite(data['rotation']):
            raise forms.ValidationError('Enter a valid rotation angle.')
        return data

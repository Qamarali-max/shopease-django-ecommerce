from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "title", "comment")
        widgets = {
            "rating": forms.Select(attrs={"class": "form-select"}, choices=Review.RATING_CHOICES),
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Review title"}),
            "comment": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Share your thoughts about this product..."}),
        }


class ProductSearchForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(
        attrs={"class": "form-control", "placeholder": "Search products, brands and categories..."}))

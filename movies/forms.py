from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(
        coerce=int,
        choices=[(i, str(i)) for i in range(1, 11)],
        widget=forms.RadioSelect,
    )

    class Meta:
        model = Review
        fields = ["rating", "text"]
        widgets = {
            "text": forms.Textarea(
                attrs={
                    "rows": 7,
                    "placeholder": "What stayed with you after the credits rolled?",
                    "maxlength": 5000,
                }
            )
        }
        labels = {"text": "Your review"}

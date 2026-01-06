from django import forms
import blog.models as models

class PostForm(forms.ModelForm):
    class Meta:
        model = models.Post
        fields = ['title', 'content', 'image']

        widgets = {
            'title' : forms.TextInput(attrs={'class' : 'form-control'}),
            'content' : forms.Textarea(attrs={'class' : 'form-control'}),
            'image' : forms.FileInput(attrs={'class' : 'form-control'})
        }

    def __init__(self, *args, **kwargs):
        super(PostForm, self).__init__(*args, **kwargs)
        self.fields['image'].required = False

class CommentForm(forms.ModelForm):
    class Meta:
        model = models.Comment
        fields = ['text']

        widgets = {
            'text' : forms.Textarea(attrs={
                'class' : 'form-control',
                'rows' : 3,
                'placeholder' : 'Fikringizni yozing...',
            })
        }
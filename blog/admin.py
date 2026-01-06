from django.contrib import admin
import blog.models as models

# Register your models here.
admin.site.register(models.Post)
admin.site.register(models.Like)
admin.site.register(models.Comment)

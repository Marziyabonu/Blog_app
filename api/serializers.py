from rest_framework import serializers
import blog.models as models

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = blog.models
        fields = '__all__'
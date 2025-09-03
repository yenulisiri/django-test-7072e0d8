from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation
from rest_framework.validators import ValidationError


class CalculationSerializer(serializers.ModelSerializer):
    """
    Serializer for the Calculation model.
    """

    class Meta:
        model = Calculation
        fields = ['id', 'first_number', 'second_number', 'operation', 'result', 'timestamp']
        read_only_fields = ['id', 'result', 'timestamp']

    def validate(self, data):
        """
        Validates the data before creating or updating a Calculation instance.
        Specifically checks for division by zero in the serializer level.
        """
        if data.get('operation') == 'divide' and data.get('second_number') == 0:
            raise ValidationError("Cannot divide by zero.")
        return data
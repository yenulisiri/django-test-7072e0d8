from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_serializer_valid_data(self):
        """Test serializer with valid data."""
        data = {
            'first_number': 5,
            'second_number': 3,
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['first_number'], 5)
        self.assertEqual(validated_data['second_number'], 3)
        self.assertEqual(validated_data['operation'], 'add')

    def test_serializer_invalid_data_division_by_zero(self):
        """Test serializer with invalid data (division by zero)."""
        data = {
            'first_number': 5,
            'second_number': 0,
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)
        self.assertEqual(serializer.errors['non_field_errors'][0], "Cannot divide by zero.")


    def test_serializer_invalid_data_min_value(self):
        """Test serializer with invalid data (negative number)."""
        data = {
            'first_number': -1,
            'second_number': 3,
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('first_number', serializer.errors)
        self.assertTrue("Ensure this value is greater than or equal to 0." in str(serializer.errors['first_number']))

    def test_serializer_create(self):
        """Test the serializer's create method."""
        data = {
            'first_number': 5,
            'second_number': 3,
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        calculation = serializer.save()
        self.assertEqual(calculation.first_number, 5)
        self.assertEqual(calculation.second_number, 3)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 8)
        self.assertIsNotNone(calculation.timestamp)

    def test_serializer_update(self):
        """Test the serializer's update method."""
        calculation = Calculation.objects.create(first_number=2, second_number=2, operation='multiply')
        data = {
            'first_number': 10,
            'second_number': 5,
            'operation': 'add'
        }

        serializer = CalculationSerializer(calculation, data=data)
        serializer.is_valid(raise_exception=True)
        updated_calculation = serializer.save()

        self.assertEqual(updated_calculation.first_number, 10)
        self.assertEqual(updated_calculation.second_number, 5)
        self.assertEqual(updated_calculation.operation, 'add')
        self.assertEqual(updated_calculation.result, 15)
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_model_creation(self):
        """Test creating a valid Calculation instance."""
        calculation = Calculation.objects.create(
            first_number=5,
            second_number=3,
            operation='add'
        )
        self.assertEqual(calculation.first_number, 5)
        self.assertEqual(calculation.second_number, 3)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 8)
        self.assertIsNotNone(calculation.timestamp)

    def test_model_validation_division_by_zero(self):
        """Test that division by zero raises a ValidationError."""
        with self.assertRaises(ValidationError) as context:
            calculation = Calculation(
                first_number=5,
                second_number=0,
                operation='divide'
            )
            calculation.clean()  # Manually trigger validation
        self.assertEqual(str(context.exception), "['Cannot divide by zero.']")


    def test_model_min_value_validation(self):
        """Test that MinValueValidator works correctly."""
        with self.assertRaises(ValidationError) as context:
            calculation = Calculation(
                first_number=-1,
                second_number=3,
                operation='add'
            )
            calculation.full_clean()  # Trigger all validations including validators

        self.assertIn('first_number', context.exception.message_dict)


    def test_model_methods_addition(self):
        """Test the save method performs addition correctly."""
        calculation = Calculation(
            first_number=5,
            second_number=3,
            operation='add'
        )
        calculation.save()
        self.assertEqual(calculation.result, 8)

    def test_model_methods_subtraction(self):
        """Test the save method performs subtraction correctly."""
        calculation = Calculation(
            first_number=5,
            second_number=3,
            operation='subtract'
        )
        calculation.save()
        self.assertEqual(calculation.result, 2)

    def test_model_methods_multiplication(self):
        """Test the save method performs multiplication correctly."""
        calculation = Calculation(
            first_number=5,
            second_number=3,
            operation='multiply'
        )
        calculation.save()
        self.assertEqual(calculation.result, 15)

    def test_model_methods_division(self):
        """Test the save method performs division correctly."""
        calculation = Calculation(
            first_number=6,
            second_number=3,
            operation='divide'
        )
        calculation.save()
        self.assertEqual(calculation.result, 2)

    def test_model_string_representation(self):
        """Test the __str__ method."""
        calculation = Calculation(
            first_number=5,
            second_number=3,
            operation='add',
            result=8
        )
        self.assertEqual(str(calculation), "5 add 3 = 8")
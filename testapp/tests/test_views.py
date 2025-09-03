from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate the client


    def test_get_calculation_list_endpoint(self):
        """Test GET requests to the calculation list endpoint."""
        Calculation.objects.create(first_number=5, second_number=3, operation='add')
        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['first_number'], '5.00000')
        self.assertEqual(response.data[0]['second_number'], '3.00000')
        self.assertEqual(response.data[0]['operation'], 'add')
        self.assertEqual(response.data[0]['result'], '8.0000000000')  # Expects String


    def test_post_calculation_endpoint_success(self):
        """Test POST requests to the calculation endpoint (success)."""
        url = reverse('calculation-list')
        data = {
            'first_number': 5,
            'second_number': 3,
            'operation': 'add'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.first_number, 5)
        self.assertEqual(calculation.second_number, 3)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 8)
        self.assertEqual(response.data['first_number'], '5.00000')
        self.assertEqual(response.data['second_number'], '3.00000')
        self.assertEqual(response.data['operation'], 'add')
        self.assertEqual(response.data['result'], '8.0000000000')  # Expects String


    def test_post_calculation_endpoint_division_by_zero(self):
        """Test POST requests to the calculation endpoint (division by zero)."""
        url = reverse('calculation-list')
        data = {
            'first_number': 5,
            'second_number': 0,
            'operation': 'divide'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
        self.assertEqual(response.data['non_field_errors'][0], "Cannot divide by zero.")
        self.assertEqual(Calculation.objects.count(), 0)  # No calculation should be saved

    def test_post_calculation_endpoint_invalid_data(self):
        """Test POST requests to the calculation endpoint (invalid data, missing field)."""
        url = reverse('calculation-list')
        data = {
            'first_number': 5,
            'operation': 'add'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('second_number', response.data)
        self.assertEqual(Calculation.objects.count(), 0)


    def test_get_calculation_detail_endpoint(self):
        """Test GET request to retrieve a specific calculation."""
        calculation = Calculation.objects.create(first_number=10, second_number=2, operation='divide')
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['first_number'], '10.00000')
        self.assertEqual(response.data['second_number'], '2.00000')
        self.assertEqual(response.data['operation'], 'divide')
        self.assertEqual(response.data['result'], '5.0000000000')

    def test_get_calculation_detail_endpoint_not_found(self):
        """Test GET request to retrieve a non-existent calculation."""
        url = reverse('calculation-detail', kwargs={'pk': 999})  # Non-existent ID
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


    def test_put_calculation_detail_endpoint(self):
        """Test PUT request to update a specific calculation."""
        calculation = Calculation.objects.create(first_number=5, second_number=5, operation='add')
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        updated_data = {
            'first_number': 10,
            'second_number': 2,
            'operation': 'divide'
        }
        response = self.client.put(url, updated_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['first_number'], '10.00000')
        self.assertEqual(response.data['second_number'], '2.00000')
        self.assertEqual(response.data['operation'], 'divide')
        self.assertEqual(response.data['result'], '5.0000000000')

        updated_calculation = Calculation.objects.get(pk=calculation.pk)
        self.assertEqual(updated_calculation.first_number, 10)  # Expect type Decimal
        self.assertEqual(updated_calculation.second_number, 2)  # Expect type Decimal
        self.assertEqual(updated_calculation.operation, 'divide')
        self.assertEqual(updated_calculation.result, 5)


    def test_put_calculation_detail_endpoint_not_found(self):
        """Test PUT request to update a non-existent calculation."""
        url = reverse('calculation-detail', kwargs={'pk': 999})  # Non-existent ID
        updated_data = {
            'first_number': 10,
            'second_number': 2,
            'operation': 'divide'
        }
        response = self.client.put(url, updated_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


    def test_delete_calculation_detail_endpoint(self):
        """Test DELETE request to delete a specific calculation."""
        calculation = Calculation.objects.create(first_number=5, second_number=5, operation='add')
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_delete_calculation_detail_endpoint_not_found(self):
        """Test DELETE request to delete a non-existent calculation."""
        url = reverse('calculation-detail', kwargs={'pk': 999})  # Non-existent ID
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
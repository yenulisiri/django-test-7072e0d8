from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer


class CalculationAPIView(APIView):
    """
    API view for performing calculations and retrieving calculation history.
    """

    def post(self, request):
        """
        Performs a calculation based on the data provided in the request.
        """
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            try:
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        """
        Retrieves the history of calculations.
        """
        calculations = Calculation.objects.all().order_by('-timestamp')
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CalculationDetailAPIView(APIView):
    """
    API view for retrieving, updating, and deleting a single Calculation instance.
    """

    def get_object(self, pk):
        """
        Helper method to retrieve a Calculation instance by its primary key.
        """
        try:
            return Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieves a Calculation instance by its primary key.
        """
        calculation = self.get_object(pk)
        if calculation:
            serializer = CalculationSerializer(calculation)
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(status=status.HTTP_404_NOT_FOUND)

    def put(self, request, pk):
        """
        Updates a Calculation instance by its primary key.
        """
        calculation = self.get_object(pk)
        if calculation:
            serializer = CalculationSerializer(calculation, data=request.data)
            if serializer.is_valid():
                try:
                    serializer.save()
                    return Response(serializer.data, status=status.HTTP_200_OK)
                except Exception as e:
                    return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk):
        """
        Deletes a Calculation instance by its primary key.
        """
        calculation = self.get_object(pk)
        if calculation:
            calculation.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(status=status.HTTP_404_NOT_FOUND)
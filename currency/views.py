from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.http import FileResponse
from django.db.models import F
import requests, random, os
from PIL import Image, ImageDraw, ImageFont
from .models import Country
from .serializers import CountrySerializer

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Country

@api_view(['GET'])
def api_status(request):
    """
    Returns total countries in DB and last refresh timestamp.
    """
    last_refresh = Country.objects.order_by('-last_refreshed_at').first()
    data = {
        "total_countries": Country.objects.count(),
        "last_refreshed_at": last_refresh.last_refreshed_at if last_refresh else None
    }
    return Response(data)
class CountryViewSet(viewsets.ModelViewSet):
    serializer_class = CountrySerializer
    queryset = Country.objects.all()
    lookup_field = 'name'
    
    def get_queryset(self):
        queryset = Country.objects.all()
        region = self.request.query_params.get('region')
        currency = self.request.query_params.get('currency')
        sort = self.request.query_params.get('sort')

        if region:
            queryset = queryset.filter(region__iexact=region)
        if currency:
            queryset = queryset.filter(currency_code__iexact=currency)
        if sort:
            if sort == "gdp_asc":
                queryset = queryset.order_by('estimated_gdp')
            elif sort == "gdp_desc":
                queryset = queryset.order_by('-estimated_gdp')

        return queryset

    @action(detail=False, methods=["post"])
    def refresh(self, request):
        """Fetch countries, update DB, and generate summary image"""
        try:
            response = requests.get(
                "https://restcountries.com/v2/all?fields=name,capital,region,population,flag,currencies"
            )
            response.raise_for_status()
            data = response.json()
        except requests.RequestException:
            return Response(
                {"error": "External data source unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        try:
            exchange_response = requests.get("https://open.er-api.com/v6/latest/USD")
            exchange_response.raise_for_status()
            exchange_data = exchange_response.json().get('rates', {})
        except requests.RequestException:
            exchange_data = {}

        Country.objects.all().delete()  # Clear existing data

        for country in data:
            name = country.get('name')
            capital = country.get('capital')
            region = country.get('region')
            population = country.get('population', 0)
            flag_url = country.get('flag')
            currencies = country.get('currencies', [])

            if currencies:
                currency_code = currencies[0].get('code')
                exchange_rate = exchange_data.get(currency_code)
                estimated_gdp = population * random.randint(1000, 2000) / exchange_rate if exchange_rate else 0
            else:
                currency_code = None
                exchange_rate = None
                estimated_gdp = 0

            Country.objects.create(
                name=name,
                capital=capital,
                region=region,
                population=population,
                currency_code=currency_code,
                exchange_rate=exchange_rate,
                estimated_gdp=estimated_gdp,
                flag_url=flag_url,
                last_refreshed_at=timezone.now()
            )

        self.generate_summary_image()
        return Response(
            {"message": "Countries refreshed successfully", "total_countries": len(data)}
        )

    @action(detail=False, methods=["get"])
    def image(self, request):
        image_path = "cache/summary.png"
        if os.path.exists(image_path):
            return FileResponse(open(image_path, 'rb'), content_type='image/png')
        return Response({"error": "Summary image not found"}, status=status.HTTP_404_NOT_FOUND)

    def generate_summary_image(self):
        image_path = "cache/summary.png"
        os.makedirs("cache", exist_ok=True)
        top_countries = Country.objects.order_by('-estimated_gdp')[:5]

        img = Image.new('RGB', (800, 600), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default()
        draw.text((20, 20), f"Total countries: {Country.objects.count()}", fill=(0, 0, 0), font=font)
        draw.text((20, 50), "Top 5 by GDP:", fill=(0, 0, 0), font=font)

        y = 80
        for c in top_countries:
            draw.text((40, y), f"{c.name}: {c.estimated_gdp}", fill=(0, 0, 0), font=font)
            y += 30

        draw.text((20, y + 20), f"Last refresh: {timezone.now()}", fill=(0, 0, 0), font=font)
        img.save(image_path)

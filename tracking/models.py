from django.db import models

# Create your models here.
class ScanRecord(models.Model):

    timestamp = models.DateTimeField(auto_now_add=True)                 # Automatically sets the field to the current timestamp when the object is created
    ip_address = models.GenericIPAddressField(null=True, blank=True)    # The IP address is optional to allow records without an associated IP.
    ipv4_address = models.GenericIPAddressField(
                    protocol="IPv4",
                    null=True, blank=True
                    )
    ipv6_address  = models.GenericIPAddressField(protocol="IPv6", null=True, blank=True)
    device_uuid   = models.CharField(max_length=36, null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)                # raw user agent string
    device_type = models.CharField(max_length=10, null=True, blank=True) # Determines device type (e.g., Mobile, desktop, etc.)
    country = models.CharField(max_length=50, null=True, blank=True)    # Determines country from IP
    city = models.CharField(max_length=100, null=True, blank=True)      # Determines city from IP
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    def __str__(self):
        
        return f"{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')} - {self.ip_address}"

class ScanCounter(models.Model):
    """
    A single‐row table that just holds a `count` we can increment on each QR visit.
    We will store exactly one row here (with pk=1), and bump `count` each time.
    """
    count = models.PositiveBigIntegerField(default=0)

    def __str__(self):
        return f"Scans so far: {self.count}"

    def counter(self):
        return f"Scans: {self.count}"
   
    # @classmethod
    # def create_record(cls, request):
    #     ip = request.META.get('REMOTE_ADDR')
    #     cls.objects.create(ip_address=ip)

    # def is_vpn(ip):
    #     response = requests.get(f"https://ipinfo.io/{ip}/json")
    #     data = response.json()
    #     # Some services provide a 'privacy' or 'vpn' field
    #     return data.get('privacy', {}).get('vpn', False)

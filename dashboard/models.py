from django.db import models

class VirtualMachine(models.Model):
    STATUS_CHOICES = [
        ('Running', 'Running'),
        ('Stopped', 'Stopped'),
        ('Provisioning', 'Provisioning'),
    ]

    id = models.CharField(max_length=50, primary_key=True, help_text="e.g. vm-82910")
    name = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Running')
    cpu = models.IntegerField(help_text="Number of vCPU cores")
    memory = models.IntegerField(help_text="RAM size in GB")
    disk = models.IntegerField(help_text="SSD storage in GB")
    node = models.CharField(max_length=100)
    ip = models.GenericIPAddressField()
    os = models.CharField(max_length=100)
    provisioned = models.DateTimeField(auto_now_add=True)
    
    # Live stats fields (telemetry)
    cpu_usage = models.FloatField(default=0.0, help_text="Current CPU usage percentage")
    memory_allocated = models.FloatField(default=0.0, help_text="Allocated RAM in GB")
    network_out = models.FloatField(default=0.0, help_text="Network throughput out in MB/s")
    total_transfer = models.CharField(max_length=50, default="0 GB")
    cpu_history = models.JSONField(default=list, help_text="Historical load measurements for graph")

    def __str__(self):
        return f"{self.name} ({self.id})"

class VMEventLog(models.Model):
    vm = models.ForeignKey(VirtualMachine, on_delete=models.CASCADE, related_name='logs')
    timestamp = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255)
    desc = models.TextField()

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.vm.name} - {self.title} at {self.timestamp}"

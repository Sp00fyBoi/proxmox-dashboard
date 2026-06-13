# Django API Endpoints for Proxmox Dashboard

This document details all the Django API endpoints required by the Proxmox React + Tailwind dashboard frontend. These endpoints support VM listing, stats calculation, VM provisioning, lifecycle management, resizing, logging, and performance telemetry.

---

## 1. Summary of API Endpoints

| Endpoint Name | URL Path | HTTP Method | Purpose |
| :--- | :--- | :--- | :--- |
| **List VMs** | `/api/vms/` | `GET` | Retrieve list of all Virtual Machines and their status/metrics. |
| **Create VM** | `/api/vms/` | `POST` | Provision and deploy a new VM with custom resource specs. |
| **Get VM Details** | `/api/vms/<str:id>/` | `GET` | Get detail configuration, telemetry, and activity logs of a VM. |
| **Start VM** | `/api/vms/<str:id>/start/` | `POST` | Start a stopped virtual machine. |
| **Stop VM** | `/api/vms/<str:id>/stop/` | `POST` | Gracefully or immediately stop a running virtual machine. |
| **Restart VM** | `/api/vms/<str:id>/restart/` | `POST` | Initiate a warm reboot on a virtual machine. |
| **Resize VM specs** | `/api/vms/<str:id>/resize/` | `PATCH` / `PUT` | Update CPU cores, RAM allocation, or NVMe storage size. |
| **Global Metrics Refresh** | `/api/vms/refresh/` | `POST` | Randomize/update real-time performance metrics (telemetry). |
| **Archive VM Logs** | `/api/vms/<str:id>/logs/archive/` | `POST` | Archive historical logs and clear the VM's active event logs. |

---

## 2. Endpoint Details

### List VMs
* **URL Path:** `/api/vms/`
* **HTTP Method:** `GET`
* **Purpose:** Fetches all virtual machines to calculate dashboard totals (Total VMs, Running, Stopped) and populate the dashboard summary table.
* **Request Body:** None
* **Response Format:** `JSON` (List of VM objects)
```json
[
  {
    "id": "vm-82910",
    "name": "prod-db-master-01",
    "status": "Running",
    "cpu": "8 vCPU",
    "memory": "16 GB",
    "disk": "250 GB",
    "node": "us-east-1a-node-04",
    "ip": "10.0.4.15",
    "os": "Ubuntu 22.04 LTS",
    "provisioned": "12 days ago",
    "cpuUsage": "14.2%",
    "memoryAllocated": "6.4",
    "networkOut": "1.2 MB/s",
    "totalTransfer": "842 GB",
    "cpuHistory": [20, 35, 15, 45, 60, 30, 25, 14],
    "logs": [
      { "time": "10:42 AM", "title": "User started VM", "desc": "Initiated by admin@company.com" }
    ]
  }
]
```

### Create VM
* **URL Path:** `/api/vms/`
* **HTTP Method:** `POST`
* **Purpose:** Queue a request to deploy a new virtual machine instance.
* **Request Body Parameters:**
  * `raw_id` (String, required): Unique numeric key suffix (e.g. `"105"` which becomes `"vm-105"`).
  * `name` (String, required): Human-readable VM label.
  * `os` (String, required): Code name for OS select. Choices: `"ubuntu-22"`, `"debian-11"`, `"centos-9"`.
  * `cpu` (Integer, required): Number of requested vCPUs.
  * `memory` (Integer, required): Size of RAM in GB.
  * `disk` (Integer, required): Size of NVMe storage in GB.
* **Response Format:** `JSON` (Newly created VM detail object)
```json
{
  "id": "vm-105",
  "name": "staging-worker-01",
  "status": "Running",
  "cpu": "2 vCPU",
  "memory": "4 GB",
  "disk": "32 GB",
  "node": "us-west-2a-node-01",
  "ip": "10.0.5.42",
  "os": "Ubuntu 22.04 LTS",
  "provisioned": "Just now",
  "cpuUsage": "15.0%",
  "memoryAllocated": "0.8",
  "networkOut": "0.1 MB/s",
  "totalTransfer": "0 GB",
  "cpuHistory": [0, 0, 0, 0, 5, 10, 15, 15],
  "logs": [
    { "time": "01:10 PM", "title": "Instance Provisioned", "desc": "VM deployment completed successfully." }
  ]
}
```

### Get VM Details
* **URL Path:** `/api/vms/<str:id>/`
* **HTTP Method:** `GET`
* **Purpose:** Fetch information, historical performance, and full activity logs for the Instance Details view page.
* **Request Body:** None
* **Response Format:** `JSON` (VM details object)

### Start VM
* **URL Path:** `/api/vms/<str:id>/start/`
* **HTTP Method:** `POST`
* **Purpose:** Power on a VM, initialize its virtual devices, and append a start record to recent events.
* **Request Body:** None
* **Response Format:** `JSON` (Updated VM details object)

### Stop VM
* **URL Path:** `/api/vms/<str:id>/stop/`
* **HTTP Method:** `POST`
* **Purpose:** Shut down database/application processes on the VM, power off the machine, and append a stop record to recent events.
* **Request Body:** None
* **Response Format:** `JSON` (Updated VM details object with `status` set to `"Stopped"`)

### Restart VM
* **URL Path:** `/api/vms/<str:id>/restart/`
* **HTTP Method:** `POST`
* **Purpose:** Perform a soft reset. Sets status to `"Provisioning"` briefly, then reboot completes and sets to `"Running"`.
* **Request Body:** None
* **Response Format:** `JSON` (Updated VM details object with temporary status)

### Resize VM Specs
* **URL Path:** `/api/vms/<str:id>/resize/`
* **HTTP Method:** `PATCH` / `PUT`
* **Purpose:** Resize the VM configuration parameters (CPU, RAM, Disk).
* **Request Body Parameters:**
  * `cpu` (Integer, optional): New number of cores.
  * `memory` (Integer, optional): New RAM size in GB.
  * `disk` (Integer, optional): New storage size in GB.
* **Response Format:** `JSON` (Updated VM details object)

### Global Metrics Refresh
* **URL Path:** `/api/vms/refresh/`
* **HTTP Method:** `POST`
* **Purpose:** Simulates the continuous real-time system metrics updates (CPU usage, Memory allocation, network stats) that change over time for active virtual machines.
* **Request Body:** None
* **Response Format:** `JSON`
```json
{
  "status": "Metrics updated successfully"
}
```

### Archive VM Logs
* **URL Path:** `/api/vms/<str:id>/logs/archive/`
* **HTTP Method:** `POST`
* **Purpose:** Consolidates activity event history logs for cold storage and adds an archival log entry.
* **Request Body:** None
* **Response Format:** `JSON`
```json
{
  "status": "Logs archived successfully"
}
```

---

## 3. Django Code Implementation Snippets

Below is a complete implementation plan utilizing the **Django REST Framework (DRF)**.

### Model Code (`models.py`)

```python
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
```

### Serializer Code (`serializers.py`)

```python
from rest_framework import serializers
from django.utils import timezone
from .models import VirtualMachine, VMEventLog

class VMEventLogSerializer(serializers.ModelSerializer):
    time = serializers.SerializerMethodField()

    class Meta:
        model = VMEventLog
        fields = ['time', 'title', 'desc']

    def get_time(self, obj):
        # Humanize dates/times like: '10:42 AM', 'Yesterday', '3 days ago'
        now = timezone.now()
        diff = now - obj.timestamp
        if diff.days == 0:
            return obj.timestamp.strftime("%I:%M %p")
        elif diff.days == 1:
            return "Yesterday"
        else:
            return f"{diff.days} days ago"

class VirtualMachineSerializer(serializers.ModelSerializer):
    cpu = serializers.SerializerMethodField()
    memory = serializers.SerializerMethodField()
    disk = serializers.SerializerMethodField()
    cpuUsage = serializers.SerializerMethodField()
    memoryAllocated = serializers.CharField(source='memory_allocated', read_only=True)
    networkOut = serializers.SerializerMethodField()
    totalTransfer = serializers.CharField(source='total_transfer', read_only=True)
    cpuHistory = serializers.ListField(child=serializers.IntegerField(), source='cpu_history', read_only=True)
    provisioned = serializers.SerializerMethodField()
    logs = VMEventLogSerializer(many=True, read_only=True)

    class Meta:
        model = VirtualMachine
        fields = [
            'id', 'name', 'status', 'cpu', 'memory', 'disk', 
            'node', 'ip', 'os', 'provisioned', 'cpuUsage', 
            'memoryAllocated', 'networkOut', 'totalTransfer', 
            'cpuHistory', 'logs'
        ]

    def get_cpu(self, obj):
        return f"{obj.cpu} vCPU"

    def get_memory(self, obj):
        return f"{obj.memory} GB"

    def get_disk(self, obj):
        return f"{obj.disk} GB"

    def get_cpuUsage(self, obj):
        return f"{obj.cpu_usage}%"

    def get_networkOut(self, obj):
        return f"{obj.network_out} MB/s"

    def get_provisioned(self, obj):
        diff = timezone.now() - obj.provisioned
        if diff.days == 0:
            return "Just now"
        elif diff.days == 1:
            return "Yesterday"
        else:
            return f"{diff.days} days ago"

class VirtualMachineCreateSerializer(serializers.ModelSerializer):
    os = serializers.ChoiceField(choices=[('ubuntu-22', 'ubuntu-22'), ('debian-11', 'debian-11'), ('centos-9', 'centos-9')])
    raw_id = serializers.CharField(source='id')

    class Meta:
        model = VirtualMachine
        fields = ['raw_id', 'name', 'cpu', 'memory', 'disk', 'os']

    def validate_raw_id(self, value):
        formatted_id = value if value.startswith("vm-") else f"vm-{value}"
        if VirtualMachine.objects.filter(id=formatted_id).exists():
            raise serializers.ValidationError("This VM ID is already in use.")
        return formatted_id

    def create(self, validated_data):
        import random
        vm_id = validated_data.get('id')
        name = validated_data.get('name')
        cpu = validated_data.get('cpu')
        memory = validated_data.get('memory')
        disk = validated_data.get('disk')
        os_choice = validated_data.get('os')

        # Map Form OS choice to long format representation
        os_map = {
            'ubuntu-22': 'Ubuntu 22.04 LTS',
            'debian-11': 'Debian 11',
            'centos-9': 'CentOS Stream 9'
        }
        os_name = os_map.get(os_choice, 'Ubuntu 22.04 LTS')

        # Determine Node based on VM ID digit configuration
        try:
            numeric_id = int(''.join(filter(str.isdigit, vm_id)))
        except ValueError:
            numeric_id = random.randint(1, 100)

        node = "us-east-1a-node-04" if numeric_id % 2 == 0 else "us-west-2a-node-01"
        ip = f"10.0.{random.randint(2, 13)}.{random.randint(1, 254)}"

        # Default telemetry values
        cpu_usage = 15.0
        memory_allocated = round(memory * 0.2, 1)
        network_out = 0.1
        total_transfer = "0 GB"
        cpu_history = [0, 0, 0, 0, 5, 10, 15, 15]

        # Save VM instance
        vm = VirtualMachine.objects.create(
            id=vm_id,
            name=name,
            status='Running',
            cpu=cpu,
            memory=memory,
            disk=disk,
            node=node,
            ip=ip,
            os=os_name,
            cpu_usage=cpu_usage,
            memory_allocated=memory_allocated,
            network_out=network_out,
            total_transfer=total_transfer,
            cpu_history=cpu_history
        )

        # Append initial VM events record
        VMEventLog.objects.create(
            vm=vm,
            title="Instance Provisioned",
            desc="VM deployment completed successfully."
        )

        return vm
```

### View Function & Class Code (`views.py`)

```python
import random
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import VirtualMachine, VMEventLog
from .serializers import (
    VirtualMachineSerializer, 
    VirtualMachineCreateSerializer, 
    VMEventLogSerializer
)

class VirtualMachineViewSet(viewsets.ModelViewSet):
    queryset = VirtualMachine.objects.all()

    def get_serializer_class(self):
        if self.action == 'create':
            return VirtualMachineCreateSerializer
        return VirtualMachineSerializer

    @action(detail=False, methods=['post'], url_path='refresh')
    def trigger_refresh(self, request):
        """
        Global refresh: randomizes VM telemetry statistics for all Running VMs,
        mirroring the UI's simulated metrics updates.
        """
        vms = VirtualMachine.objects.filter(status='Running')
        for vm in vms:
            new_cpu = round(random.uniform(5.0, 45.0), 1)
            new_ram = round(vm.memory * random.uniform(0.2, 0.6), 1)
            new_net = round(random.uniform(0.1, 3.6), 1)
            
            history = vm.cpu_history
            if not history or len(history) < 8:
                history = [0] * 8
            history = history[1:] + [int(new_cpu)]
            
            vm.cpu_usage = new_cpu
            vm.memory_allocated = new_ram
            vm.network_out = new_net
            vm.cpu_history = history
            vm.save()
            
        return Response({"status": "Metrics updated successfully"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        vm = self.get_object()
        if vm.status == 'Running':
            return Response({"error": "VM is already running"}, status=status.HTTP_400_BAD_REQUEST)
        
        vm.status = 'Running'
        vm.cpu_usage = 12.0
        vm.memory_allocated = round(vm.memory * 0.3, 1)
        vm.network_out = 0.5
        vm.cpu_history = [5, 8, 10, 12, 11, 14, 15, 12]
        vm.save()

        VMEventLog.objects.create(
            vm=vm,
            title="User started VM",
            desc="Initiated by administrator"
        )
        
        serializer = self.get_serializer(vm)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def stop(self, request, pk=None):
        vm = self.get_object()
        if vm.status == 'Stopped':
            return Response({"error": "VM is already stopped"}, status=status.HTTP_400_BAD_REQUEST)
            
        vm.status = 'Stopped'
        vm.cpu_usage = 0.0
        vm.memory_allocated = 0.0
        vm.network_out = 0.0
        vm.cpu_history = [0] * 8
        vm.save()

        VMEventLog.objects.create(
            vm=vm,
            title="User stopped VM",
            desc="Terminated active databases and services"
        )
        
        serializer = self.get_serializer(vm)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def restart(self, request, pk=None):
        vm = self.get_object()
        
        vm.status = 'Provisioning'
        vm.cpu_usage = 0.5
        vm.memory_allocated = 0.2
        vm.cpu_history = [0] * 8
        vm.save()

        VMEventLog.objects.create(
            vm=vm,
            title="System reboot initiated",
            desc="Warm restart instruction received"
        )
        
        serializer = self.get_serializer(vm)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['put', 'patch'])
    def resize(self, request, pk=None):
        vm = self.get_object()
        cpu = request.data.get('cpu')
        memory = request.data.get('memory')
        disk = request.data.get('disk')

        updated = False
        if cpu is not None:
            vm.cpu = int(cpu)
            updated = True
        if memory is not None:
            vm.memory = int(memory)
            updated = True
        if disk is not None:
            vm.disk = int(disk)
            updated = True

        if updated:
            vm.save()
            VMEventLog.objects.create(
                vm=vm,
                title="Hardware Configuration Resized",
                desc=f"Updated specs: {vm.cpu} vCPU, {vm.memory} GB RAM, {vm.disk} GB Storage."
            )
            serializer = self.get_serializer(vm)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        return Response(
            {"error": "No valid hardware configuration fields provided (cpu, memory, disk)."}, 
            status=status.HTTP_400_BAD_REQUEST
        )

    @action(detail=True, methods=['post'], url_path='logs/archive')
    def archive_logs(self, request, pk=None):
        vm = self.get_object()
        
        VMEventLog.objects.create(
            vm=vm,
            title="Logs Archived",
            desc="Complete system log archive created and stored."
        )
        
        return Response({"status": "Logs archived successfully"}, status=status.HTTP_200_OK)
```

### URL Patterns Code (`urls.py`)

```python
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import VirtualMachineViewSet

# Initialize DRF Router
router = DefaultRouter()
router.register(r'vms', VirtualMachineViewSet, basename='vm')

urlpatterns = [
    path('', include(router.urls)),
]
```

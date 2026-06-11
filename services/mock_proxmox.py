# mock_proxmox.py

# In-memory storage for mock VMs
MOCK_VMS = [
    {"vmid": 101, "name": "Test-VM-1", "status": "running", "node": "pve"},
    {"vmid": 102, "name": "Test-VM-2", "status": "stopped", "node": "pve"},
]


class MockStatus:
    def __init__(self, vmid):
        self.vmid = vmid

    def start(self):
        self.action = "start"
        return self

    def stop(self):
        self.action = "stop"
        return self

    def post(self):
        for vm in MOCK_VMS:
            if vm["vmid"] == self.vmid:
                if getattr(self, "action", None) == "start":
                    vm["status"] = "running"
                elif getattr(self, "action", None) == "stop":
                    vm["status"] = "stopped"
                return {"success": True}
        return {"error": "VM not found"}


class MockQemu:
    def __init__(self, node):
        self.node = node

    def __call__(self, vmid=None):
        self.vmid = vmid
        return self

    def create(self, vmid, name, memory, cores):
        new_vm = {
            "vmid": vmid,
            "name": name,
            "status": "stopped",
            "node": self.node,
            "memory": memory,
            "cores": cores,
        }
        MOCK_VMS.append(new_vm)
        return {"success": True}

    @property
    def status(self):
        return MockStatus(self.vmid)


class MockNode:
    def __init__(self, node):
        self.node = node
        self.qemu_obj = MockQemu(node)

    def qemu(self, vmid=None):
        return self.qemu_obj(vmid)


class MockResources:
    def get(self, type=None):
        if type == "vm":
            return MOCK_VMS
        return []


class MockProxmox:
    def cluster(self):
        return self

    @property
    def resources(self):
        return MockResources()

    def nodes(self, node):
        return MockNode(node)
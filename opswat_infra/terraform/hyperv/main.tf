terraform {
  required_providers {
    hyperv = {
      source  = "taliesins/hyperv"
      version = "~> 1.0.4"
    }
  }
}

provider "hyperv" {
  # Note: The Hyper-V provider requires running Terraform with Administrator privileges.
}

resource "hyperv_vhd" "ubuntu_disk" {
  path = "C:\\HyperV\\Virtual Hard Disks\\ubuntu_vm.vhdx"
  # You would normally specify a source image or base VHDX for Ubuntu here, e.g.:
  # source = "C:\\path\\to\\ubuntu-server-cloudimg-amd64.vhdx"
  size = 50 * 1024 * 1024 * 1024 # 50 GB
}

resource "hyperv_machine_instance" "ubuntu_vm" {
  name                   = "Ubuntu-CTO-Hub-Simulation"
  generation             = 2
  processor_count        = 2
  memory_startup_bytes   = 4 * 1024 * 1024 * 1024 # 4 GB
  dynamic_memory         = true
  
  # Connect to the default virtual switch
  network_adaptors {
    name        = "External"
    switch_name = "Default Switch"
  }

  hard_disk_drives {
    controller_type     = "Scsi"
    controller_number   = 0
    controller_location = 0
    path                = hyperv_vhd.ubuntu_disk.path
  }
}

output "vm_name" {
  value = hyperv_machine_instance.ubuntu_vm.name
}

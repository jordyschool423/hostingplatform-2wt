lowest_port_number = 8000
highest_port_number = 8999
all_ports = set(range(lowest_port_number,highest_port_number+1))
def find_available_port(used_ports):
    
    if all_ports.issubset(used_ports) :
            raise RuntimeError("no available ports")

    port = set(range(lowest_port_number,highest_port_number+1)).difference(used_ports)
    lowest_available = min(port)
    return lowest_available


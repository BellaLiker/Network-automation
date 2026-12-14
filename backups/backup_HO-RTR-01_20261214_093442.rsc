# 2026-12-14 09:34:41 by RouterOS 7.25.3
# system id = +AtfsL6TWgJ
#
/interface ethernet
set [ find default-name=ether1 ] disable-running-check=no
/ip dhcp-client
add interface=ether1 name=client1

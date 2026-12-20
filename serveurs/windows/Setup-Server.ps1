param(
    [string]$Interface = 'Ethernet',
    [switch]$InstallDns
)
$ErrorActionPreference = 'Stop'

if (-not (Get-NetIPAddress -IPAddress 192.168.20.20 -ErrorAction SilentlyContinue)) {
    Set-NetIPInterface -InterfaceAlias $Interface -Dhcp Disabled
    New-NetIPAddress -InterfaceAlias $Interface -IPAddress 192.168.20.20 -PrefixLength 24 -DefaultGateway 192.168.20.1 | Out-Null
}

Install-WindowsFeature DHCP -IncludeManagementTools | Out-Null
if ($InstallDns) { Install-WindowsFeature DNS -IncludeManagementTools | Out-Null }

if ((Get-CimInstance Win32_ComputerSystem).PartOfDomain) {
    Add-DhcpServerInDC -IPAddress 192.168.20.20
}

if (-not (Get-DhcpServerv4Scope -ScopeId 192.168.5.0 -ErrorAction SilentlyContinue)) {
    Add-DhcpServerv4Scope -Name 'VLAN5' -StartRange 192.168.5.10 -EndRange 192.168.5.100 -SubnetMask 255.255.255.0 -State Active
}
Set-DhcpServerv4OptionValue -ScopeId 192.168.5.0 -Router 192.168.5.1
if ($InstallDns) { Set-DhcpServerv4OptionValue -ScopeId 192.168.5.0 -DnsServer 192.168.20.20 -Force }
Restart-Service DHCPServer

if (-not (Get-NetFirewallRule -Name 'Maquette-ICMP' -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -Name 'Maquette-ICMP' -DisplayName 'Maquette ICMP' -Protocol ICMPv4 -IcmpType 8 -Action Allow | Out-Null
    New-NetFirewallRule -Name 'Maquette-Zabbix' -DisplayName 'Maquette agent Zabbix' -Protocol TCP -LocalPort 10050 -RemoteAddress 192.168.20.30 -Action Allow | Out-Null
}
Get-DhcpServerv4Scope

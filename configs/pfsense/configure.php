<?php
// Remplace la configuration existante : exporter config.xml avant.
require_once("config.inc");
require_once("functions.inc");
global $config;

$config['interfaces'] = [
    'wan'  => ['enable' => '', 'if' => 'em0', 'descr' => 'WAN', 'ipaddr' => '10.0.0.1', 'subnet' => '30', 'gateway' => 'R1_GW'],
    'lan'  => ['enable' => '', 'if' => 'em1', 'descr' => 'ADMIN', 'ipaddr' => '192.168.50.1', 'subnet' => '24'],
    'opt1' => ['enable' => '', 'if' => 'em2', 'descr' => 'SERVERS', 'ipaddr' => '192.168.20.1', 'subnet' => '24'],
    'opt2' => ['enable' => '', 'if' => 'em3', 'descr' => 'DMZ', 'ipaddr' => '192.168.30.1', 'subnet' => '24'],
];
unset($config['dhcpd']['lan']['enable']);

$config['gateways'] = [
    'gateway_item' => [[
        'interface' => 'wan', 'gateway' => '10.0.0.2', 'name' => 'R1_GW',
        'weight' => '1', 'ipprotocol' => 'inet', 'descr' => 'R1',
    ]],
    'defaultgw4' => 'R1_GW',
];
$config['staticroutes'] = ['route' => []];
foreach (['192.168.5.0/24' => 'VLAN 5', '192.168.10.0/24' => 'VLAN 10', '192.168.100.0/30' => 'R2-Agence'] as $net => $descr) {
    $config['staticroutes']['route'][] = ['network' => $net, 'gateway' => 'R1_GW', 'descr' => $descr];
}

$config['nat']['outbound'] = ['mode' => 'disabled'];

$config['aliases'] = ['alias' => []];
function add_alias($name, $type, $values, $descr) {
    global $config;
    $config['aliases']['alias'][] = [
        'name' => $name, 'type' => $type, 'address' => implode(' ', $values), 'descr' => $descr,
        'detail' => implode('||', array_fill(0, count($values), '')),
    ];
}
add_alias('VLAN_USERS', 'network', ['192.168.5.0/24', '192.168.10.0/24'], 'Postes utilisateurs');
add_alias('RESEAUX_INTERNES', 'network', ['192.168.5.0/24', '192.168.10.0/24', '192.168.20.0/24', '192.168.50.0/24', '192.168.100.0/30', '10.0.0.0/29'], 'Tout sauf la DMZ');
add_alias('LIENS_ROUTEURS', 'network', ['10.0.0.0/30', '10.0.0.4/30'], 'Liens de transit');
add_alias('RELAIS_DHCP', 'host', ['192.168.5.1', '192.168.10.1', '192.168.100.2'], 'Adresses du Routeur Agence');
add_alias('HOTES_SUPERVISES', 'host', ['192.168.20.20', '192.168.20.50', '192.168.30.10'], 'Agents Zabbix');
add_alias('PORTS_WEB', 'port', ['80', '443'], 'HTTP et HTTPS');
add_alias('PORTS_SORTIE', 'port', ['53', '80', '443'], 'DNS, HTTP, HTTPS');

const WINSRV = '192.168.20.20';
const ZABBIX = '192.168.20.30';
const WEB    = '192.168.30.10';

$config['filter']['rule'] = [];
function rule($if, $action, $proto, $src, $dst, $port, $descr) {
    global $config;
    $r = [
        'id' => '', 'tracker' => (string)(1700000000 + count($config['filter']['rule'])),
        'type' => $action, 'interface' => $if, 'ipprotocol' => 'inet',
        'source' => $src === 'any' ? ['any' => ''] : ['address' => $src],
        'destination' => $dst === 'any' ? ['any' => ''] : ['address' => $dst],
        'descr' => $descr,
    ];
    if ($proto !== 'any') { $r['protocol'] = $proto; }
    if ($proto === 'tcp' || $proto === 'udp' || $proto === 'tcp/udp') { $r['statetype'] = 'keep state'; }
    if ($port !== null) { $r['destination']['port'] = $port; }
    if ($action === 'block') { $r['log'] = ''; }
    $config['filter']['rule'][] = $r;
}

// WAN
rule('wan', 'block', 'any',     'VLAN_USERS',     '192.168.50.0/24', null,        'Isoler ADMIN');
rule('wan', 'block', 'tcp',     'VLAN_USERS',     WINSRV,            '3389',      'Pas de RDP');
rule('wan', 'block', 'tcp',     'VLAN_USERS',     WINSRV,            '22',        'Pas de SSH');
rule('wan', 'pass',  'tcp/udp', 'VLAN_USERS',     WINSRV,            '53',        'DNS');
rule('wan', 'pass',  'tcp',     'VLAN_USERS',     WINSRV,            '443',       'HTTPS');
rule('wan', 'pass',  'udp',     'RELAIS_DHCP',    WINSRV,            '67',        'Relais DHCP');
rule('wan', 'pass',  'icmp',    'VLAN_USERS',     WINSRV,            null,        'Ping serveur Windows');
rule('wan', 'pass',  'icmp',    'VLAN_USERS',     '10.0.0.1',        null,        'Ping pfSense (test C5)');
rule('wan', 'pass',  'tcp',     'any',            WEB,               'PORTS_WEB', 'Web DMZ (VLAN et externe)');
rule('wan', 'pass',  'icmp',    'LIENS_ROUTEURS', '10.0.0.1',        null,        'Ping depuis les routeurs');
rule('wan', 'pass',  'icmp',    'LIENS_ROUTEURS', '192.168.30.0/24', null,        'Ping routeurs vers DMZ');

// SERVERS
rule('opt1', 'pass',  'udp',  WINSRV,            'RELAIS_DHCP',      '67',           'Reponses DHCP au relais');
rule('opt1', 'block', 'any',  '192.168.20.0/24', 'VLAN_USERS',       null,           'Pas de connexion vers les postes');
rule('opt1', 'block', 'any',  '192.168.20.0/24', '192.168.50.0/24',  null,           'Isoler ADMIN');
rule('opt1', 'pass',  'tcp',  ZABBIX,            'HOTES_SUPERVISES', '10050',        'Agents Zabbix');
rule('opt1', 'pass',  'icmp', '192.168.20.0/24', 'any',              null,           'Diagnostic');
rule('opt1', 'pass',  'tcp/udp', ZABBIX,         'any',              'PORTS_SORTIE', 'Mises a jour Zabbix');

// DMZ
rule('opt2', 'block', 'any',     '192.168.30.0/24', 'RESEAUX_INTERNES', null, 'DMZ isolee du reseau interne');
rule('opt2', 'pass',  'icmp',    '192.168.30.0/24', 'any',              null, 'ICMP');
rule('opt2', 'pass',  'tcp/udp', '192.168.30.0/24', 'any',              '53', 'DNS');
rule('opt2', 'pass',  'tcp',     '192.168.30.0/24', 'any',              '80', 'HTTP');

// ADMIN
rule('lan', 'pass', 'any', '192.168.50.0/24', 'any', null, 'Administration');

write_config("Maquette : interfaces, routes, NAT et regles");
echo count($config['filter']['rule']) . " regles ecrites. Redemarrer pfSense pour tout appliquer.\n";

# Hide all GUI menus
set env(VMDNOUSERRC) 1
menu main on
menu tk off

package require topotools
package require pbctools

after 3000

set num_input [llength $argv]

if {$num_input == 0} {
	exit
} elseif {$num_input == 1} {
	topo readlammpsdata [lindex $argv 0]
} elseif {$num_input == 1} {
	topo readlammpsdata [lindex $argv 0]
	animate delete beg 0 end -1 skip 0 0
	mol addfile [lindex $argv 1] type lammpstrj first 0 last -1 step 1 waitfor -1 0
} else {
	exit
}

topo guessatom element mass

mol addrep 0

mol modcolor 0 0 Element
mol modcolor 1 0 Element

mol modstyle 0 0 DynamicBonds 1.700000 0.100000 12.000000
mol modstyle 1 0 VDW 0.100000 12.000000

pbc wrap -shiftcenter "25 25 0"

display resetview

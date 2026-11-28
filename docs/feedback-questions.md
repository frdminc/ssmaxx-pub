# Technical feedback questions

1. **LM3886 availability:** Is the LM3886TF/NOPB still a practical choice for the Channel A booster, and what verified supply and thermal limits should the design account for?
2. **Reed-relay switching:** Do the cited HV reed relays have a defensible rating for the design's 97.5 W worst-case switching condition, including DC interruption and contact life? What test evidence or derating would you require?
3. **HCPL-7520 carrier:** Is there a suitable through-hole carrier for the HCPL-7520 Option 060, or is a small custom SMD carrier the more reliable route? Which creepage and clearance details should govern its layout?
4. **AMC1311B carrier:** What creepage, clearance, slot, and contamination assumptions should govern a carrier for the AMC1311B DWV package at the stated working and fault voltages?
5. **MKP bank capacitors:** Are the listed 2 kV MKP values suitable for the pulse bank given the stated pulse energy, repetition rate, peak current, and measured-before-fitting gate? What additional pulse-current or lifetime data are needed?
6. **63 mA output fuse:** How should the time-lag fuse be evaluated against the 100–160 mA pulse range and the permitted fault-clearing times? Is there a better fuse or protection method with a clearer pulse/I²t case?
7. **CCFL inverter alternatives:** What currently available battery-fed inverter or discrete converter could replace the obsolete CCFL module while preserving the required output range and fault containment?
8. **IEC 60601 creepage practice:** Are the stated creepage and clearance distances, barrier assumptions, and measurement gates appropriate for this architecture? Which insulation class, pollution degree, material group, or applied-part classification assumptions need to be made explicit?

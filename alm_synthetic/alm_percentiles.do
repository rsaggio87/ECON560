import delimited "alm_synthetic.csv", clear varnames(1)


local V nra_gedmath_1_6 nri_dcp_0_100 rc_sts_0_1 rm_fingdex_1_5 nrm_eyehand_0_10

* weights are stored rounded; renormalise so each year sums to exactly 1
foreach y in 1960 1970 {
    quietly summarize emp_share_`y', meanonly
    quietly replace emp_share_`y' = emp_share_`y'/(r(mean)*_N)
}

display _n "RAW SCALES: five variables, five different units"
summarize `V'

foreach v of local V {
    sort `v'
    quietly gen double _cum = sum(emp_share_1960)
    quietly by `v': gen double _end = _cum[_N]
    quietly by `v': gen double _bw  = sum(emp_share_1960)
    quietly by `v': replace   _bw   = _bw[_N]
    quietly gen double p_`v' = 100*(_end - _bw/2)
    drop _cum _end _bw
    label var p_`v' "centile of 1960 distribution"
}

display _n "MEAN PERCENTILE  (1960 = 50 by construction)"
foreach v of local V {
    quietly summarize p_`v' [aw=emp_share_1960], meanonly
    local m60 = r(mean)
    quietly summarize p_`v' [aw=emp_share_1970], meanonly
    local m70 = r(mean)
    local d = `m70' - `m60'
    display %-18s "`v'" "  1960: " %7.4f `m60' "   1970: " %6.2f `m70' "   change: " %6.2f `d'
}

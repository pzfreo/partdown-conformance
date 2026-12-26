BEGIN { FS="," }
$2=="transforms" {
    split($4,m," ")
    det=m[1]*(m[6]*m[11]-m[7]*m[10])-m[2]*(m[5]*m[11]-m[7]*m[9])+m[3]*(m[5]*m[10]-m[6]*m[9])
    group=det<0 ? "reflected" : (det>1+1e-14 || det<1-1e-14 ? "scaled" : "rigid")
    print group, $1
}

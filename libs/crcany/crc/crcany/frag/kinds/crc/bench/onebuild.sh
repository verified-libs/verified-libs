000260	gen=$(grep -v '^#' ../generated.lock | sha256sum | cut -c1-64)

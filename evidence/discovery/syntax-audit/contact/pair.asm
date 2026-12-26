partdown 2
assembly "Pair" {
  use left = part("block.part")
  use right = part("block.part")
  frame a = place(origin:[0,0,0],z:[0,0,1])
  frame b = place(origin:[3,0,0],z:[0,0,1])
  joint one = fixed(a,left.foot,same_way:true)
  joint two = fixed(b,right.foot,same_way:true)
  check no_collisions()
}

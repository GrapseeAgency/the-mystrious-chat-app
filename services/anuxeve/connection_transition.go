package main

import "math"

// connectionTransition is called while both accounts and the current
// connection revision are protected by the transaction. It never
// interprets an outgoing request as permission to accept it.
func connectionTransition(c connectionRow, owner, action string, prior int64) (connectionRow, error) {
	if prior != c.Revision || c.Revision == math.MaxInt64 {
		return c, fail(409, "Connection changed. Refresh and retry.")
	}
	switch view := c.view(owner); {
	case oneOf(action, "spark", "flare") && view == "none":
		c.State = "pending"
		c.Requester = &owner
		c.SignalKind = action
	case action == "accept" && view == "incoming":
		c.State = "accepted"
	case action == "decline" && view == "incoming",
		action == "cancel" && view == "outgoing",
		action == "remove" && view == "connected":
		c.State = "none"
		c.Requester = nil
		c.SignalKind = "spark"
	default:
		return c, fail(409, "Action unavailable.")
	}
	c.Revision++
	return c, nil
}

package main

import (
	"context"
	"database/sql"
	"database/sql/driver"
	"time"
)

// Only one gateway may own the ephemeral room fabric on a database. The
// existing native deployment is one gateway; an additional process fails
// closed rather than creating a second roster with the same conversation ID.
// Multi-gateway routing must direct live-room paths to the lease owner.
const relayLockClass = 1720501
const relayLockKey = 14320601
const relayLeaseProofSQL = `SELECT EXISTS(SELECT 1 FROM pg_locks
  WHERE locktype='advisory' AND mode='ExclusiveLock' AND granted AND objsubid=2
  AND database=(SELECT oid FROM pg_database WHERE datname=current_database())
  AND classid=$1::oid AND objid=$2::oid AND pid=$3)`

type nativeRelayLease struct {
	pid int
	instance string
}

func (h *nativeRoomRelay) lease() nativeRelayLease {
	h.mu.Lock()
	defer h.mu.Unlock()
	return nativeRelayLease{h.pid,h.instance}
}

func (h *nativeRoomRelay) activateLease(pid int) error {
	id,err:=randomHex(16)
	if err!=nil{return err}
	h.mu.Lock()
	defer h.mu.Unlock()
	h.pid,h.instance=pid,id
	h.rooms=make(map[string]*nativeRelayRoom)
	h.seats=make(map[string]*nativeRelaySeat)
	h.retired=make(map[string]time.Time)
	return nil
}

func (h *nativeRoomRelay) endLease() {
	h.mu.Lock()
	defer h.mu.Unlock()
	for _,room:=range h.rooms{room.signal()}
	h.pid,h.instance=0,""
	h.rooms=nil
	h.seats=nil
	h.retired=nil
}

func nativeRelayProveLease(ctx context.Context,tx *sql.Tx,lease nativeRelayLease) error {
	if lease.pid<=0 || lease.instance==""{return fail(503,"Live rooms are temporarily unavailable.")}
	var owns bool
	if err:=tx.QueryRowContext(ctx,relayLeaseProofSQL,relayLockClass,relayLockKey,lease.pid).Scan(&owns);err!=nil{return err}
	if !owns{return fail(503,"Live rooms are temporarily unavailable.")}
	return nil
}

func (h *nativeRoomRelay) runLease(ctx context.Context,db *sql.DB) {
	for ctx.Err()==nil {
		h.tryLease(ctx,db)
		timer:=time.NewTimer(2*time.Second)
		select {case <-ctx.Done():timer.Stop();return;case <-timer.C:}
	}
}

func (h *nativeRoomRelay) tryLease(ctx context.Context,db *sql.DB) {
	acquire,cancel:=context.WithTimeout(ctx,2*time.Second)
	conn,err:=db.Conn(acquire)
	if err!=nil{cancel();return}
	defer conn.Close()
	var pid int
	var held bool
	err=conn.QueryRowContext(acquire,"SELECT pg_backend_pid(),pg_try_advisory_lock($1,$2)",relayLockClass,relayLockKey).Scan(&pid,&held)
	cancel()
	if err!=nil{
		// An interrupted acquisition may have taken the session lock. Do
		// not return that physical connection to the ordinary query pool.
		_ = conn.Raw(func(any)error{return driver.ErrBadConn})
		return
	}
	if !held{return}
	defer func(){
		release,done:=context.WithTimeout(context.Background(),time.Second)
		defer done()
		var unlocked bool
		if e:=conn.QueryRowContext(release,"SELECT pg_advisory_unlock($1,$2)",relayLockClass,relayLockKey).Scan(&unlocked);e!=nil||!unlocked{
			_ = conn.Raw(func(any)error{return driver.ErrBadConn})
		}
	}()
	if h.activateLease(pid)!=nil{return}
	defer h.endLease()
	ticker:=time.NewTicker(time.Second);defer ticker.Stop()
	for {
		select {
		case <-ctx.Done():return
		case <-ticker.C:
			check,done:=context.WithTimeout(ctx,time.Second)
			var same,valid bool
			err=conn.QueryRowContext(check,"SELECT pg_backend_pid()=$1",pid).Scan(&same)
			if err==nil&&same{err=conn.QueryRowContext(check,relayLeaseProofSQL,relayLockClass,relayLockKey,pid).Scan(&valid)}
			done()
			if err!=nil||!same||!valid{return}
		}
	}
}

package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"io"
	"os"
	"time"
)

type nativeMembershipReadiness struct {
	Version int `json:"version"`
	Mode string `json:"mode"`
	EnableFlag bool `json:"enableFlag"`
	CheckoutPolicyVersion string `json:"checkoutPolicyVersion,omitempty"`
	CheckoutApprovalMatches bool `json:"checkoutApprovalMatches"`
	LocalConfigurationReady bool `json:"localConfigurationReady"`
	PlayPro bool `json:"playProConfigured"`
	PlayElite bool `json:"playEliteConfigured"`
	ApplePro bool `json:"appleProConfigured"`
	AppleElite bool `json:"appleEliteConfigured"`
	AppleNotifications bool `json:"appleNotificationsConfigured"`
	PlayNotifications bool `json:"playNotificationsConfigured"`
	Missing []string `json:"localBlockers"`
	External []string `json:"externalNotChecked"`
}

// Explicit operator-only invocation. This path exits without starting an HTTP
// listener, background workers, schema changes, account actions or provider traffic.
func writeNativeMembershipReadiness(output io.Writer) bool {
	r:=nativeMembershipReadiness{Version:1,Mode:"production",Missing:[]string{},
		EnableFlag:os.Getenv("ANUXEVE_NATIVE_BILLING_ENABLED")=="1",
		External:[]string{"store approvals, product sale status, native application binding and console permissions",
			"approved Terms, Privacy and subscription disclosures",
			"live signing, provider delivery and device acceptance",
			"operator rollout approval and optional feature provisioning"}}
	mode:=os.Getenv("ANUXEVE_NATIVE_BILLING_MODE")
	if mode=="review"{r.Mode="review"}else if mode!=""&&mode!="production"{
		r.Mode="unrecognized";r.Missing=append(r.Missing,"billing_mode")
	}
	if len(r.Missing)==0{
		dsn:=os.Getenv("DATABASE_URL")
		if dsn==""{
			r.Missing=append(r.Missing,"database_configuration")
		}else{
			db,err:=sql.Open("pgx",dsn)
			if err!=nil{r.Missing=append(r.Missing,"database_configuration")}else{
				defer db.Close()
				db.SetMaxOpenConns(1)
				ctx,cancel:=context.WithTimeout(context.Background(),5*time.Second)
				defer cancel()
				tx,err:=db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
				if err!=nil{r.Missing=append(r.Missing,"database_readonly_unavailable")}else{
					defer tx.Rollback()
					b,err:=prepareNativeStoreBilling(ctx,tx)
					if err!=nil{
						var reason storeConfigurationFailure
						if errors.As(err,&reason){r.Missing=append(r.Missing,string(reason))}else{r.Missing=append(r.Missing,"configuration_unavailable")}
					}else{
						if b.play!=nil{
							for _,tier:=range b.play.products{
								r.PlayPro=r.PlayPro||tier=="pro";r.PlayElite=r.PlayElite||tier=="elite"
							}
						}
						if b.apple!=nil{
							for _,tier:=range b.apple.products{
								r.ApplePro=r.ApplePro||tier=="pro";r.AppleElite=r.AppleElite||tier=="elite"
							}
						}
						r.AppleNotifications=b.appleEvents;r.PlayNotifications=b.playEvents!=nil
						if !r.ApplePro{r.Missing=append(r.Missing,"apple_pro_product")}
						if !r.AppleElite{r.Missing=append(r.Missing,"apple_elite_product")}
						if r.Mode=="production"{
							if !r.PlayPro{r.Missing=append(r.Missing,"play_pro_product_and_base_plan")}
							if !r.PlayElite{r.Missing=append(r.Missing,"play_elite_product_and_base_plan")}
						}
					}
				}
			}
		}
	}
	legal,legalErr:=loadNativeLegalRelease(os.Getenv("ANUXEVE_APPROVED_POLICY_FILE"),time.Now())
	if legalErr!=nil||legal.checkoutPolicyVersion()==""{
		r.Missing=append(r.Missing,"approved_checkout_policy_release")
	}else if oneOf(r.Mode,"production","review"){
		r.CheckoutPolicyVersion=legal.checkoutPolicyVersion()
		approval:=os.Getenv(nativeCheckoutApprovalSetting(r.Mode))
		r.CheckoutApprovalMatches=approval==r.CheckoutPolicyVersion
		if approval==""{
			r.Missing=append(r.Missing,"checkout_rollout_approval_missing")
		}else if !r.CheckoutApprovalMatches{
			r.Missing=append(r.Missing,"checkout_rollout_approval_mismatch")
		}
	}
	r.LocalConfigurationReady=len(r.Missing)==0
	e:=json.NewEncoder(output);e.SetIndent("","  ")
	if e.Encode(r)!=nil{return false}
	return r.LocalConfigurationReady
}

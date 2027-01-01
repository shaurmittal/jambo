
export type Json = string | number | boolean | null | { [key: string]: Json | undefined } | Json[]

export type Database = {
  
  "graphql_public": {
          Tables: {
            [_ in never]: never
          }
          Views: {
            [_ in never]: never
          }
          Functions: {
            "graphql":
{ Args: { "extensions"?: Json,"operationName"?: string,"query"?: string,"variables"?: Json }; Returns: Json
                           }
          }
          Enums: {
            [_ in never]: never
          }
          CompositeTypes: {
            [_ in never]: never
          }
        },"public": {
          Tables: {
            "actions": {
                  Row: {
                    "created_at": string,"decision_id": string,"executed_at": string | null,"id": string,"kind": Database["public"]['Enums']["recommendation_kind"],"recommendation_id": string,"result": NonNullable<Json>,"status": Database["public"]['Enums']["action_status"],"store_id": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"decision_id": string,"executed_at"?: string | null,"id"?: string,"kind": Database["public"]['Enums']["recommendation_kind"],"recommendation_id": string,"result"?: NonNullable<Json>,"status": Database["public"]['Enums']["action_status"],"store_id": string,"updated_at"?: string
                  }
                  Update: {
                    "created_at"?: string,"decision_id"?: string,"executed_at"?: string | null,"id"?: string,"kind"?: Database["public"]['Enums']["recommendation_kind"],"recommendation_id"?: string,"result"?: NonNullable<Json>,"status"?: Database["public"]['Enums']["action_status"],"store_id"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "actions_decision_id_recommendation_id_fkey"
      columns: ["decision_id","recommendation_id"]
isOneToOne: false
      referencedRelation: "recommendation_decisions"
      referencedColumns: ["id","recommendation_id"]
    },{
      foreignKeyName: "actions_recommendation_id_store_id_fkey"
      columns: ["recommendation_id","store_id"]
isOneToOne: false
      referencedRelation: "recommendations"
      referencedColumns: ["id","store_id"]
    },{
      foreignKeyName: "actions_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"activity_events": {
                  Row: {
                    "actor_name": string,"created_at": string,"id": string,"kind": string,"occurred_at": string,"store_id": string,"summary": string | null,"verb": string
                  }
                  ComputedFields: never
                  Insert: {
                    "actor_name": string,"created_at"?: string,"id"?: string,"kind": string,"occurred_at": string,"store_id": string,"summary"?: string | null,"verb": string
                  }
                  Update: {
                    "actor_name"?: string,"created_at"?: string,"id"?: string,"kind"?: string,"occurred_at"?: string,"store_id"?: string,"summary"?: string | null,"verb"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "activity_events_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"agenda_items": {
                  Row: {
                    "created_at": string,"detail": string | null,"due_on": string,"id": string,"kind": string,"store_id": string,"title": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"detail"?: string | null,"due_on": string,"id"?: string,"kind": string,"store_id": string,"title": string,"updated_at"?: string
                  }
                  Update: {
                    "created_at"?: string,"detail"?: string | null,"due_on"?: string,"id"?: string,"kind"?: string,"store_id"?: string,"title"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "agenda_items_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"bills": {
                  Row: {
                    "amount_cents": number,"created_at": string,"due_on": string,"id": string,"kind": Database["public"]['Enums']["bill_kind"],"paid_on": string | null,"payee": string,"purchase_order_id": string | null,"store_id": string,"supplier_id": string | null,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "amount_cents": number,"created_at"?: string,"due_on": string,"id"?: string,"kind": Database["public"]['Enums']["bill_kind"],"paid_on"?: string | null,"payee": string,"purchase_order_id"?: string | null,"store_id": string,"supplier_id"?: string | null,"updated_at"?: string
                  }
                  Update: {
                    "amount_cents"?: number,"created_at"?: string,"due_on"?: string,"id"?: string,"kind"?: Database["public"]['Enums']["bill_kind"],"paid_on"?: string | null,"payee"?: string,"purchase_order_id"?: string | null,"store_id"?: string,"supplier_id"?: string | null,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "bills_purchase_order_id_store_id_fkey"
      columns: ["purchase_order_id","store_id"]
isOneToOne: false
      referencedRelation: "purchase_orders"
      referencedColumns: ["id","store_id"]
    },{
      foreignKeyName: "bills_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    },{
      foreignKeyName: "bills_supplier_id_store_id_fkey"
      columns: ["supplier_id","store_id"]
isOneToOne: false
      referencedRelation: "suppliers"
      referencedColumns: ["id","store_id"]
    }
                  ]
                },"cash_outlook": {
                  Row: {
                    "as_of_date": string,"cash_after_bills_cents": number,"created_at": string,"daily_points": NonNullable<Json>,"horizon_days": number,"id": string,"store_id": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "as_of_date": string,"cash_after_bills_cents": number,"created_at"?: string,"daily_points"?: NonNullable<Json>,"horizon_days": number,"id"?: string,"store_id": string,"updated_at"?: string
                  }
                  Update: {
                    "as_of_date"?: string,"cash_after_bills_cents"?: number,"created_at"?: string,"daily_points"?: NonNullable<Json>,"horizon_days"?: number,"id"?: string,"store_id"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "cash_outlook_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"daily_store_metrics": {
                  Row: {
                    "business_date": string,"cogs_cents": number,"created_at": string,"id": string,"labor_cost_cents": number | null,"missed_demand_cents": number,"missed_demand_requests": number,"sales_cents": number,"store_id": string,"transactions": number,"units": number,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "business_date": string,"cogs_cents": number,"created_at"?: string,"id"?: string,"labor_cost_cents"?: number | null,"missed_demand_cents": number,"missed_demand_requests": number,"sales_cents": number,"store_id": string,"transactions": number,"units": number,"updated_at"?: string
                  }
                  Update: {
                    "business_date"?: string,"cogs_cents"?: number,"created_at"?: string,"id"?: string,"labor_cost_cents"?: number | null,"missed_demand_cents"?: number,"missed_demand_requests"?: number,"sales_cents"?: number,"store_id"?: string,"transactions"?: number,"units"?: number,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "daily_store_metrics_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"demand_forecast_hourly": {
                  Row: {
                    "baseline_transactions": number,"created_at": string,"expected_sales_cents": number,"expected_transactions": number,"hour_start": string,"id": string,"model_version": string | null,"source": Database["public"]['Enums']["forecast_source"],"store_id": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "baseline_transactions": number,"created_at"?: string,"expected_sales_cents": number,"expected_transactions": number,"hour_start": string,"id"?: string,"model_version"?: string | null,"source": Database["public"]['Enums']["forecast_source"],"store_id": string,"updated_at"?: string
                  }
                  Update: {
                    "baseline_transactions"?: number,"created_at"?: string,"expected_sales_cents"?: number,"expected_transactions"?: number,"hour_start"?: string,"id"?: string,"model_version"?: string | null,"source"?: Database["public"]['Enums']["forecast_source"],"store_id"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "demand_forecast_hourly_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"demand_requests": {
                  Row: {
                    "bought_instead": string | null,"created_at": string,"id": string,"logged_by_name": string,"outcome": Database["public"]['Enums']["demand_outcome"],"requested_at": string,"size": string | null,"store_id": string,"style_id": string | null,"style_name": string,"value_cents": number | null
                  }
                  ComputedFields: never
                  Insert: {
                    "bought_instead"?: string | null,"created_at"?: string,"id"?: string,"logged_by_name"?: string,"outcome": Database["public"]['Enums']["demand_outcome"],"requested_at"?: string,"size"?: string | null,"store_id": string,"style_id"?: string | null,"style_name": string,"value_cents"?: number | null
                  }
                  Update: {
                    "bought_instead"?: string | null,"created_at"?: string,"id"?: string,"logged_by_name"?: string,"outcome"?: Database["public"]['Enums']["demand_outcome"],"requested_at"?: string,"size"?: string | null,"store_id"?: string,"style_id"?: string | null,"style_name"?: string,"value_cents"?: number | null
                  }
                  Relationships: [
                    {
      foreignKeyName: "demand_requests_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    },{
      foreignKeyName: "demand_requests_style_id_store_id_fkey"
      columns: ["style_id","store_id"]
isOneToOne: false
      referencedRelation: "styles"
      referencedColumns: ["id","store_id"]
    }
                  ]
                },"employee_availability": {
                  Row: {
                    "available_from": string,"available_to": string,"created_at": string,"employee_id": string,"id": string,"store_id": string,"updated_at": string,"weekday": number
                  }
                  ComputedFields: never
                  Insert: {
                    "available_from": string,"available_to": string,"created_at"?: string,"employee_id": string,"id"?: string,"store_id": string,"updated_at"?: string,"weekday": number
                  }
                  Update: {
                    "available_from"?: string,"available_to"?: string,"created_at"?: string,"employee_id"?: string,"id"?: string,"store_id"?: string,"updated_at"?: string,"weekday"?: number
                  }
                  Relationships: [
                    {
      foreignKeyName: "employee_availability_employee_id_store_id_fkey"
      columns: ["employee_id","store_id"]
isOneToOne: false
      referencedRelation: "employees"
      referencedColumns: ["id","store_id"]
    },{
      foreignKeyName: "employee_availability_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"employee_pay": {
                  Row: {
                    "created_at": string,"employee_id": string,"hourly_rate_cents": number,"id": string,"store_id": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"employee_id": string,"hourly_rate_cents": number,"id"?: string,"store_id": string,"updated_at"?: string
                  }
                  Update: {
                    "created_at"?: string,"employee_id"?: string,"hourly_rate_cents"?: number,"id"?: string,"store_id"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "employee_pay_employee_id_store_id_fkey"
      columns: ["employee_id","store_id"]
isOneToOne: false
      referencedRelation: "employees"
      referencedColumns: ["id","store_id"]
    },{
      foreignKeyName: "employee_pay_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"employees": {
                  Row: {
                    "color": Database["public"]['Enums']["employee_color"],"created_at": string,"full_name": string,"id": string,"is_active": boolean,"max_weekly_hours": number,"role_title": string,"store_id": string,"updated_at": string,"user_id": string | null
                  }
                  ComputedFields: never
                  Insert: {
                    "color"?: Database["public"]['Enums']["employee_color"],"created_at"?: string,"full_name": string,"id"?: string,"is_active"?: boolean,"max_weekly_hours": number,"role_title": string,"store_id": string,"updated_at"?: string,"user_id"?: string | null
                  }
                  Update: {
                    "color"?: Database["public"]['Enums']["employee_color"],"created_at"?: string,"full_name"?: string,"id"?: string,"is_active"?: boolean,"max_weekly_hours"?: number,"role_title"?: string,"store_id"?: string,"updated_at"?: string,"user_id"?: string | null
                  }
                  Relationships: [
                    {
      foreignKeyName: "employees_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"expenses": {
                  Row: {
                    "amount_cents": number,"category": Database["public"]['Enums']["expense_category"],"created_at": string,"id": string,"note": string | null,"spent_on": string,"store_id": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "amount_cents": number,"category": Database["public"]['Enums']["expense_category"],"created_at"?: string,"id"?: string,"note"?: string | null,"spent_on": string,"store_id": string,"updated_at"?: string
                  }
                  Update: {
                    "amount_cents"?: number,"category"?: Database["public"]['Enums']["expense_category"],"created_at"?: string,"id"?: string,"note"?: string | null,"spent_on"?: string,"store_id"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "expenses_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"memberships": {
                  Row: {
                    "created_at": string,"id": string,"role": Database["public"]['Enums']["store_role"],"store_id": string,"updated_at": string,"user_id": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"id"?: string,"role": Database["public"]['Enums']["store_role"],"store_id": string,"updated_at"?: string,"user_id": string
                  }
                  Update: {
                    "created_at"?: string,"id"?: string,"role"?: Database["public"]['Enums']["store_role"],"store_id"?: string,"updated_at"?: string,"user_id"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "memberships_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"organizations": {
                  Row: {
                    "created_at": string,"id": string,"name": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"id"?: string,"name": string,"updated_at"?: string
                  }
                  Update: {
                    "created_at"?: string,"id"?: string,"name"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    
                  ]
                },"profiles": {
                  Row: {
                    "avatar_url": string | null,"created_at": string,"full_name": string | null,"id": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "avatar_url"?: string | null,"created_at"?: string,"full_name"?: string | null,"id": string,"updated_at"?: string
                  }
                  Update: {
                    "avatar_url"?: string | null,"created_at"?: string,"full_name"?: string | null,"id"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    
                  ]
                },"purchase_order_lines": {
                  Row: {
                    "created_at": string,"id": string,"purchase_order_id": string,"quantity": number,"received_quantity": number,"size": string,"store_id": string,"style_id": string,"unit_cost_cents": number,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"id"?: string,"purchase_order_id": string,"quantity": number,"received_quantity"?: number,"size": string,"store_id": string,"style_id": string,"unit_cost_cents": number,"updated_at"?: string
                  }
                  Update: {
                    "created_at"?: string,"id"?: string,"purchase_order_id"?: string,"quantity"?: number,"received_quantity"?: number,"size"?: string,"store_id"?: string,"style_id"?: string,"unit_cost_cents"?: number,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "purchase_order_lines_purchase_order_id_store_id_fkey"
      columns: ["purchase_order_id","store_id"]
isOneToOne: false
      referencedRelation: "purchase_orders"
      referencedColumns: ["id","store_id"]
    },{
      foreignKeyName: "purchase_order_lines_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    },{
      foreignKeyName: "purchase_order_lines_style_id_store_id_fkey"
      columns: ["style_id","store_id"]
isOneToOne: false
      referencedRelation: "styles"
      referencedColumns: ["id","store_id"]
    }
                  ]
                },"purchase_orders": {
                  Row: {
                    "created_at": string,"expected_on": string,"id": string,"number": string,"ordered_on": string,"received_on": string | null,"status": Database["public"]['Enums']["purchase_order_status"],"store_id": string,"supplier_id": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"expected_on": string,"id"?: string,"number": string,"ordered_on": string,"received_on"?: string | null,"status": Database["public"]['Enums']["purchase_order_status"],"store_id": string,"supplier_id": string,"updated_at"?: string
                  }
                  Update: {
                    "created_at"?: string,"expected_on"?: string,"id"?: string,"number"?: string,"ordered_on"?: string,"received_on"?: string | null,"status"?: Database["public"]['Enums']["purchase_order_status"],"store_id"?: string,"supplier_id"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "purchase_orders_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    },{
      foreignKeyName: "purchase_orders_supplier_id_store_id_fkey"
      columns: ["supplier_id","store_id"]
isOneToOne: false
      referencedRelation: "suppliers"
      referencedColumns: ["id","store_id"]
    }
                  ]
                },"recommendation_decisions": {
                  Row: {
                    "created_at": string,"decided_at": string,"decision": Database["public"]['Enums']["decision_kind"],"final_payload": Json | null,"id": string,"original_payload": NonNullable<Json>,"recommendation_id": string,"skip_note": string | null,"skip_reason": Database["public"]['Enums']["skip_reason"] | null,"store_id": string,"user_id": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"decided_at"?: string,"decision": Database["public"]['Enums']["decision_kind"],"final_payload"?: Json | null,"id"?: string,"original_payload": NonNullable<Json>,"recommendation_id": string,"skip_note"?: string | null,"skip_reason"?: Database["public"]['Enums']["skip_reason"] | null,"store_id": string,"user_id": string
                  }
                  Update: {
                    "created_at"?: string,"decided_at"?: string,"decision"?: Database["public"]['Enums']["decision_kind"],"final_payload"?: Json | null,"id"?: string,"original_payload"?: NonNullable<Json>,"recommendation_id"?: string,"skip_note"?: string | null,"skip_reason"?: Database["public"]['Enums']["skip_reason"] | null,"store_id"?: string,"user_id"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "recommendation_decisions_recommendation_id_store_id_fkey"
      columns: ["recommendation_id","store_id"]
isOneToOne: false
      referencedRelation: "recommendations"
      referencedColumns: ["id","store_id"]
    },{
      foreignKeyName: "recommendation_decisions_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"recommendations": {
                  Row: {
                    "category": Database["public"]['Enums']["recommendation_category"],"confidence": Database["public"]['Enums']["recommendation_confidence"],"created_at": string,"dedupe_key": string,"evidence": NonNullable<Json>,"expires_at": string | null,"for_date": string,"generated_by": Database["public"]['Enums']["recommendation_generator"],"generator_version": string | null,"id": string,"impact_cents": number,"kind": Database["public"]['Enums']["recommendation_kind"],"metrics": NonNullable<Json>,"payload": NonNullable<Json>,"reasons_against": NonNullable<Json>,"reasons_for": NonNullable<Json>,"status": Database["public"]['Enums']["recommendation_status"],"store_id": string,"summary": string,"title": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "category": Database["public"]['Enums']["recommendation_category"],"confidence": Database["public"]['Enums']["recommendation_confidence"],"created_at"?: string,"dedupe_key": string,"evidence": NonNullable<Json>,"expires_at"?: string | null,"for_date": string,"generated_by": Database["public"]['Enums']["recommendation_generator"],"generator_version"?: string | null,"id"?: string,"impact_cents": number,"kind": Database["public"]['Enums']["recommendation_kind"],"metrics": NonNullable<Json>,"payload": NonNullable<Json>,"reasons_against": NonNullable<Json>,"reasons_for": NonNullable<Json>,"status"?: Database["public"]['Enums']["recommendation_status"],"store_id": string,"summary": string,"title": string,"updated_at"?: string
                  }
                  Update: {
                    "category"?: Database["public"]['Enums']["recommendation_category"],"confidence"?: Database["public"]['Enums']["recommendation_confidence"],"created_at"?: string,"dedupe_key"?: string,"evidence"?: NonNullable<Json>,"expires_at"?: string | null,"for_date"?: string,"generated_by"?: Database["public"]['Enums']["recommendation_generator"],"generator_version"?: string | null,"id"?: string,"impact_cents"?: number,"kind"?: Database["public"]['Enums']["recommendation_kind"],"metrics"?: NonNullable<Json>,"payload"?: NonNullable<Json>,"reasons_against"?: NonNullable<Json>,"reasons_for"?: NonNullable<Json>,"status"?: Database["public"]['Enums']["recommendation_status"],"store_id"?: string,"summary"?: string,"title"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "recommendations_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"schedule_weeks": {
                  Row: {
                    "created_at": string,"id": string,"published_at": string,"published_by": string | null,"removed_since_published": number,"store_id": string,"updated_at": string,"week_start_date": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"id"?: string,"published_at"?: string,"published_by"?: string | null,"removed_since_published"?: number,"store_id": string,"updated_at"?: string,"week_start_date": string
                  }
                  Update: {
                    "created_at"?: string,"id"?: string,"published_at"?: string,"published_by"?: string | null,"removed_since_published"?: number,"store_id"?: string,"updated_at"?: string,"week_start_date"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "schedule_weeks_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"shifts": {
                  Row: {
                    "break_minutes": number,"created_at": string,"employee_id": string | null,"ends_at": string,"id": string,"note": string | null,"published_at": string | null,"recommendation_id": string | null,"source": Database["public"]['Enums']["shift_source"],"starts_at": string,"status": Database["public"]['Enums']["shift_status"],"store_id": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "break_minutes"?: number,"created_at"?: string,"employee_id"?: string | null,"ends_at": string,"id"?: string,"note"?: string | null,"published_at"?: string | null,"recommendation_id"?: string | null,"source"?: Database["public"]['Enums']["shift_source"],"starts_at": string,"status"?: Database["public"]['Enums']["shift_status"],"store_id": string,"updated_at"?: string
                  }
                  Update: {
                    "break_minutes"?: number,"created_at"?: string,"employee_id"?: string | null,"ends_at"?: string,"id"?: string,"note"?: string | null,"published_at"?: string | null,"recommendation_id"?: string | null,"source"?: Database["public"]['Enums']["shift_source"],"starts_at"?: string,"status"?: Database["public"]['Enums']["shift_status"],"store_id"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "shifts_employee_id_store_id_fkey"
      columns: ["employee_id","store_id"]
isOneToOne: false
      referencedRelation: "employees"
      referencedColumns: ["id","store_id"]
    },{
      foreignKeyName: "shifts_recommendation_fkey"
      columns: ["recommendation_id","store_id"]
isOneToOne: false
      referencedRelation: "recommendations"
      referencedColumns: ["id","store_id"]
    },{
      foreignKeyName: "shifts_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"store_hours": {
                  Row: {
                    "closes_at": string | null,"created_at": string,"id": string,"is_closed": boolean,"opens_at": string | null,"store_id": string,"updated_at": string,"weekday": number
                  }
                  ComputedFields: never
                  Insert: {
                    "closes_at"?: string | null,"created_at"?: string,"id"?: string,"is_closed"?: boolean,"opens_at"?: string | null,"store_id": string,"updated_at"?: string,"weekday": number
                  }
                  Update: {
                    "closes_at"?: string | null,"created_at"?: string,"id"?: string,"is_closed"?: boolean,"opens_at"?: string | null,"store_id"?: string,"updated_at"?: string,"weekday"?: number
                  }
                  Relationships: [
                    {
      foreignKeyName: "store_hours_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"stores": {
                  Row: {
                    "calibration_started_on": string | null,"created_at": string,"currency": string,"gross_margin_target_pct": number,"id": string,"is_demo": boolean,"label": string,"labor_target_pct": number,"latitude": number | null,"longitude": number | null,"min_rest_hours": number,"min_staff_on_floor": number,"name": string,"organization_id": string,"overtime_weekly_hours": number,"timezone": string,"transactions_per_staff_hour": number,"updated_at": string,"week_starts_on": number
                  }
                  ComputedFields: never
                  Insert: {
                    "calibration_started_on"?: string | null,"created_at"?: string,"currency"?: string,"gross_margin_target_pct": number,"id"?: string,"is_demo"?: boolean,"label": string,"labor_target_pct": number,"latitude"?: number | null,"longitude"?: number | null,"min_rest_hours"?: number,"min_staff_on_floor"?: number,"name": string,"organization_id": string,"overtime_weekly_hours"?: number,"timezone": string,"transactions_per_staff_hour": number,"updated_at"?: string,"week_starts_on"?: number
                  }
                  Update: {
                    "calibration_started_on"?: string | null,"created_at"?: string,"currency"?: string,"gross_margin_target_pct"?: number,"id"?: string,"is_demo"?: boolean,"label"?: string,"labor_target_pct"?: number,"latitude"?: number | null,"longitude"?: number | null,"min_rest_hours"?: number,"min_staff_on_floor"?: number,"name"?: string,"organization_id"?: string,"overtime_weekly_hours"?: number,"timezone"?: string,"transactions_per_staff_hour"?: number,"updated_at"?: string,"week_starts_on"?: number
                  }
                  Relationships: [
                    {
      foreignKeyName: "stores_organization_id_fkey"
      columns: ["organization_id"]
isOneToOne: false
      referencedRelation: "organizations"
      referencedColumns: ["id"]
    }
                  ]
                },"style_weekly_sales": {
                  Row: {
                    "created_at": string,"id": string,"sales_cents": number,"store_id": string,"style_id": string,"units": number,"updated_at": string,"week_start_date": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"id"?: string,"sales_cents": number,"store_id": string,"style_id": string,"units": number,"updated_at"?: string,"week_start_date": string
                  }
                  Update: {
                    "created_at"?: string,"id"?: string,"sales_cents"?: number,"store_id"?: string,"style_id"?: string,"units"?: number,"updated_at"?: string,"week_start_date"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "style_weekly_sales_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    },{
      foreignKeyName: "style_weekly_sales_style_id_store_id_fkey"
      columns: ["style_id","store_id"]
isOneToOne: false
      referencedRelation: "styles"
      referencedColumns: ["id","store_id"]
    }
                  ]
                },"styles": {
                  Row: {
                    "category": Database["public"]['Enums']["style_category"],"created_at": string,"first_stocked_on": string,"id": string,"last_sold_on": string | null,"name": string,"price_cents": number,"store_id": string,"supplier_id": string,"unit_cost_cents": number,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "category": Database["public"]['Enums']["style_category"],"created_at"?: string,"first_stocked_on": string,"id"?: string,"last_sold_on"?: string | null,"name": string,"price_cents": number,"store_id": string,"supplier_id": string,"unit_cost_cents": number,"updated_at"?: string
                  }
                  Update: {
                    "category"?: Database["public"]['Enums']["style_category"],"created_at"?: string,"first_stocked_on"?: string,"id"?: string,"last_sold_on"?: string | null,"name"?: string,"price_cents"?: number,"store_id"?: string,"supplier_id"?: string,"unit_cost_cents"?: number,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "styles_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    },{
      foreignKeyName: "styles_supplier_id_store_id_fkey"
      columns: ["supplier_id","store_id"]
isOneToOne: false
      referencedRelation: "suppliers"
      referencedColumns: ["id","store_id"]
    }
                  ]
                },"suppliers": {
                  Row: {
                    "created_at": string,"id": string,"lead_time_days": number,"minimum_order_cents": number | null,"name": string,"notes": string | null,"order_email": string | null,"payment_terms_days": number,"store_id": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"id"?: string,"lead_time_days": number,"minimum_order_cents"?: number | null,"name": string,"notes"?: string | null,"order_email"?: string | null,"payment_terms_days": number,"store_id": string,"updated_at"?: string
                  }
                  Update: {
                    "created_at"?: string,"id"?: string,"lead_time_days"?: number,"minimum_order_cents"?: number | null,"name"?: string,"notes"?: string | null,"order_email"?: string | null,"payment_terms_days"?: number,"store_id"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "suppliers_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"time_off": {
                  Row: {
                    "created_at": string,"employee_id": string,"ends_on": string,"id": string,"reason": string | null,"starts_on": string,"store_id": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"employee_id": string,"ends_on": string,"id"?: string,"reason"?: string | null,"starts_on": string,"store_id": string,"updated_at"?: string
                  }
                  Update: {
                    "created_at"?: string,"employee_id"?: string,"ends_on"?: string,"id"?: string,"reason"?: string | null,"starts_on"?: string,"store_id"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "time_off_employee_id_store_id_fkey"
      columns: ["employee_id","store_id"]
isOneToOne: false
      referencedRelation: "employees"
      referencedColumns: ["id","store_id"]
    },{
      foreignKeyName: "time_off_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                },"variants": {
                  Row: {
                    "created_at": string,"id": string,"on_hand": number,"size": string,"sold_last_28_days": number,"sort_order": number,"store_id": string,"style_id": string,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "created_at"?: string,"id"?: string,"on_hand": number,"size": string,"sold_last_28_days": number,"sort_order": number,"store_id": string,"style_id": string,"updated_at"?: string
                  }
                  Update: {
                    "created_at"?: string,"id"?: string,"on_hand"?: number,"size"?: string,"sold_last_28_days"?: number,"sort_order"?: number,"store_id"?: string,"style_id"?: string,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "variants_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    },{
      foreignKeyName: "variants_style_id_store_id_fkey"
      columns: ["style_id","store_id"]
isOneToOne: false
      referencedRelation: "styles"
      referencedColumns: ["id","store_id"]
    }
                  ]
                },"weather_daily": {
                  Row: {
                    "condition": Database["public"]['Enums']["weather_condition"],"created_at": string,"fetched_at": string,"forecast_date": string,"id": string,"store_id": string,"temp_high_f": number,"temp_low_f": number,"temp_now_f": number | null,"updated_at": string
                  }
                  ComputedFields: never
                  Insert: {
                    "condition": Database["public"]['Enums']["weather_condition"],"created_at"?: string,"fetched_at"?: string,"forecast_date": string,"id"?: string,"store_id": string,"temp_high_f": number,"temp_low_f": number,"temp_now_f"?: number | null,"updated_at"?: string
                  }
                  Update: {
                    "condition"?: Database["public"]['Enums']["weather_condition"],"created_at"?: string,"fetched_at"?: string,"forecast_date"?: string,"id"?: string,"store_id"?: string,"temp_high_f"?: number,"temp_low_f"?: number,"temp_now_f"?: number | null,"updated_at"?: string
                  }
                  Relationships: [
                    {
      foreignKeyName: "weather_daily_store_id_fkey"
      columns: ["store_id"]
isOneToOne: false
      referencedRelation: "stores"
      referencedColumns: ["id"]
    }
                  ]
                }
          }
          Views: {
            [_ in never]: never
          }
          Functions: {
            "approve_recommendation":
{ Args: { "edited_payload"?: Json,"outcome": Database["public"]['Enums']["action_status"],"target_recommendation": string }; Returns: {
              "created_at": string,
"decision_id": string,
"executed_at": string | null,
"id": string,
"kind": Database["public"]['Enums']["recommendation_kind"],
"recommendation_id": string,
"result": NonNullable<Json>,
"status": Database["public"]['Enums']["action_status"],
"store_id": string,
"updated_at": string
            }
                          SetofOptions: {
        from: "*"
        to: "actions"
        isOneToOne: true
        isSetofReturn: false
      } },
"has_store_role":
{ Args: { "allowed_roles": (Database["public"]['Enums']["store_role"])[],"target_store": string }; Returns: boolean
                           },
"is_store_member":
{ Args: { "target_store": string }; Returns: boolean
                           },
"post_schedule_week":
{ Args: { "target_store": string,"week_start": string }; Returns: {
              "created_at": string,
"id": string,
"published_at": string,
"published_by": string | null,
"removed_since_published": number,
"store_id": string,
"updated_at": string,
"week_start_date": string
            }
                          SetofOptions: {
        from: "*"
        to: "schedule_weeks"
        isOneToOne: true
        isSetofReturn: false
      } },
"save_employee":
{ Args: { "new_availability": Json,"new_color": Database["public"]['Enums']["employee_color"],"new_full_name": string,"new_hourly_rate_cents": number,"new_max_weekly_hours": number,"new_role_title": string,"target_employee"?: string,"target_store": string }; Returns: string
                           },
"save_staffing_suggestions":
{ Args: { "filled_suggestions": (string)[],"new_suggestions": Json,"target_store": string }; Returns: {
              "category": Database["public"]['Enums']["recommendation_category"],
"confidence": Database["public"]['Enums']["recommendation_confidence"],
"created_at": string,
"dedupe_key": string,
"evidence": NonNullable<Json>,
"expires_at": string | null,
"for_date": string,
"generated_by": Database["public"]['Enums']["recommendation_generator"],
"generator_version": string | null,
"id": string,
"impact_cents": number,
"kind": Database["public"]['Enums']["recommendation_kind"],
"metrics": NonNullable<Json>,
"payload": NonNullable<Json>,
"reasons_against": NonNullable<Json>,
"reasons_for": NonNullable<Json>,
"status": Database["public"]['Enums']["recommendation_status"],
"store_id": string,
"summary": string,
"title": string,
"updated_at": string
            }[]
                          SetofOptions: {
        from: "*"
        to: "recommendations"
        isOneToOne: false
        isSetofReturn: true
      } },
"skip_recommendation":
{ Args: { "note"?: string,"reason"?: Database["public"]['Enums']["skip_reason"],"target_recommendation": string }; Returns: {
              "created_at": string,
"decided_at": string,
"decision": Database["public"]['Enums']["decision_kind"],
"final_payload": Json | null,
"id": string,
"original_payload": NonNullable<Json>,
"recommendation_id": string,
"skip_note": string | null,
"skip_reason": Database["public"]['Enums']["skip_reason"] | null,
"store_id": string,
"user_id": string
            }
                          SetofOptions: {
        from: "*"
        to: "recommendation_decisions"
        isOneToOne: true
        isSetofReturn: false
      } },
"undo_recommendation":
{ Args: { "target_recommendation": string }; Returns: {
              "created_at": string,
"decided_at": string,
"decision": Database["public"]['Enums']["decision_kind"],
"final_payload": Json | null,
"id": string,
"original_payload": NonNullable<Json>,
"recommendation_id": string,
"skip_note": string | null,
"skip_reason": Database["public"]['Enums']["skip_reason"] | null,
"store_id": string,
"user_id": string
            }
                          SetofOptions: {
        from: "*"
        to: "recommendation_decisions"
        isOneToOne: true
        isSetofReturn: false
      } }
          }
          Enums: {
            "action_status": "pending"|"done"|"failed"|"needs_connection"|"undone","bill_kind": "supplier"|"rent"|"wages"|"utilities"|"other","decision_kind": "approved"|"edited"|"skipped"|"undone","demand_outcome": "left"|"bought_other"|"will_wait","employee_color": "brand"|"mustard"|"lilac"|"success","expense_category": "rent"|"wages"|"owner_pay"|"card_fees"|"freight"|"marketing"|"utilities"|"software"|"insurance"|"other","forecast_source": "seed"|"rules"|"model","purchase_order_status": "sent"|"part_received"|"received","recommendation_category": "inventory"|"pricing"|"staffing","recommendation_confidence": "early"|"medium"|"high","recommendation_generator": "seed"|"rules"|"model","recommendation_kind": "reorder"|"markdown"|"add_shift","recommendation_status": "pending"|"approved"|"edited"|"skipped"|"expired","shift_source": "manual"|"jambo"|"copied","shift_status": "draft"|"published","skip_reason": "not_now"|"disagree_with_numbers"|"already_handled"|"other","store_role": "owner"|"manager"|"staff","style_category": "sneakers"|"running"|"boots"|"sandals"|"kids"|"accessories"|"apparel","weather_condition": "sunny"|"mostly_sunny"|"partly_cloudy"|"cloudy"|"fog"|"rain"|"snow"|"thunderstorm"
          }
          CompositeTypes: {
            [_ in never]: never
          }
        }
}

type DatabaseWithoutInternals = Omit<Database, '__InternalSupabase'>

type DefaultSchema = DatabaseWithoutInternals[Extract<keyof Database, "public">]

export type Tables<
  DefaultSchemaTableNameOrOptions extends
    | keyof (DefaultSchema["Tables"] & DefaultSchema["Views"])
    | { schema: keyof DatabaseWithoutInternals },
  TableName extends DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals
  }
    ? keyof (DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"] &
        DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Views"])
    : never = never
> = DefaultSchemaTableNameOrOptions extends { schema: keyof DatabaseWithoutInternals }
  ? (DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"] &
      DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Views"])[TableName] extends {
      Row: infer R
    }
    ? R
    : never
  : DefaultSchemaTableNameOrOptions extends keyof (DefaultSchema["Tables"] & DefaultSchema["Views"])
  ? (DefaultSchema["Tables"] & DefaultSchema["Views"])[DefaultSchemaTableNameOrOptions] extends {
      Row: infer R
    }
    ? R
    : never
  : never

export type TablesInsert<
  DefaultSchemaTableNameOrOptions extends
    | keyof DefaultSchema["Tables"]
    | { schema: keyof DatabaseWithoutInternals },
  TableName extends DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"]
    : never = never
> = DefaultSchemaTableNameOrOptions extends { schema: keyof DatabaseWithoutInternals }
  ? DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"][TableName] extends {
      Insert: infer I
    }
    ? I
    : never
  : DefaultSchemaTableNameOrOptions extends keyof DefaultSchema["Tables"]
  ? DefaultSchema["Tables"][DefaultSchemaTableNameOrOptions] extends {
      Insert: infer I
    }
    ? I
    : never
  : never

export type TablesUpdate<
  DefaultSchemaTableNameOrOptions extends
    | keyof DefaultSchema["Tables"]
    | { schema: keyof DatabaseWithoutInternals },
  TableName extends DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"]
    : never = never
> = DefaultSchemaTableNameOrOptions extends { schema: keyof DatabaseWithoutInternals }
  ? DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"][TableName] extends {
      Update: infer U
    }
    ? U
    : never
  : DefaultSchemaTableNameOrOptions extends keyof DefaultSchema["Tables"]
  ? DefaultSchema["Tables"][DefaultSchemaTableNameOrOptions] extends {
      Update: infer U
    }
    ? U
    : never
  : never

export type Enums<
  DefaultSchemaEnumNameOrOptions extends
    | keyof DefaultSchema["Enums"]
    | { schema: keyof DatabaseWithoutInternals },
  EnumName extends DefaultSchemaEnumNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaEnumNameOrOptions["schema"]]["Enums"]
    : never = never
> = DefaultSchemaEnumNameOrOptions extends { schema: keyof DatabaseWithoutInternals }
  ? DatabaseWithoutInternals[DefaultSchemaEnumNameOrOptions["schema"]]["Enums"][EnumName]
  : DefaultSchemaEnumNameOrOptions extends keyof DefaultSchema["Enums"]
  ? DefaultSchema["Enums"][DefaultSchemaEnumNameOrOptions]
  : never

export type CompositeTypes<
  PublicCompositeTypeNameOrOptions extends
    | keyof DefaultSchema["CompositeTypes"]
    | { schema: keyof DatabaseWithoutInternals },
  CompositeTypeName extends PublicCompositeTypeNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals
  }
    ? keyof DatabaseWithoutInternals[PublicCompositeTypeNameOrOptions["schema"]]["CompositeTypes"]
    : never = never
> = PublicCompositeTypeNameOrOptions extends { schema: keyof DatabaseWithoutInternals }
  ? DatabaseWithoutInternals[PublicCompositeTypeNameOrOptions["schema"]]["CompositeTypes"][CompositeTypeName]
  : PublicCompositeTypeNameOrOptions extends keyof DefaultSchema["CompositeTypes"]
  ? DefaultSchema["CompositeTypes"][PublicCompositeTypeNameOrOptions]
  : never

export const Constants = {
  "graphql_public": {
          Enums: {
            
          }
        },"public": {
          Enums: {
            "action_status": ["pending", "done", "failed", "needs_connection", "undone"],"bill_kind": ["supplier", "rent", "wages", "utilities", "other"],"decision_kind": ["approved", "edited", "skipped", "undone"],"demand_outcome": ["left", "bought_other", "will_wait"],"employee_color": ["brand", "mustard", "lilac", "success"],"expense_category": ["rent", "wages", "owner_pay", "card_fees", "freight", "marketing", "utilities", "software", "insurance", "other"],"forecast_source": ["seed", "rules", "model"],"purchase_order_status": ["sent", "part_received", "received"],"recommendation_category": ["inventory", "pricing", "staffing"],"recommendation_confidence": ["early", "medium", "high"],"recommendation_generator": ["seed", "rules", "model"],"recommendation_kind": ["reorder", "markdown", "add_shift"],"recommendation_status": ["pending", "approved", "edited", "skipped", "expired"],"shift_source": ["manual", "jambo", "copied"],"shift_status": ["draft", "published"],"skip_reason": ["not_now", "disagree_with_numbers", "already_handled", "other"],"store_role": ["owner", "manager", "staff"],"style_category": ["sneakers", "running", "boots", "sandals", "kids", "accessories", "apparel"],"weather_condition": ["sunny", "mostly_sunny", "partly_cloudy", "cloudy", "fog", "rain", "snow", "thunderstorm"]
          }
        }
} as const

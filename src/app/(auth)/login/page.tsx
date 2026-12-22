import type { Metadata } from "next";
import { Suspense } from "react";
import { BearMark } from "@/components/bear-mark";
import { Card, CardContent } from "@/components/ui/card";
import { isDemoSignInAvailable } from "@/features/auth/demo-sign-in";
import { DemoSignInForm } from "@/features/auth/demo-sign-in-form";
import { LinkErrorNotice } from "@/features/auth/link-error-notice";
import { SignInForm } from "@/features/auth/sign-in-form";
import { demoAccounts, demoStores } from "@/lib/demo/accounts";

export const metadata: Metadata = { title: "Sign in" };

export default function LoginPage({ searchParams }: PageProps<"/login">) {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col justify-center gap-6 px-4 py-8">
      <Card>
        <CardContent className="flex flex-col gap-5">
          <div className="flex items-center gap-2.5">
            <BearMark size={28} />
            <span className="text-title font-bold">jambo</span>
          </div>
          <h1 className="text-greeting">Sign in to Jambo</h1>
          <SignInForm
            notice={
              // Reading the address waits for a real visit. Everything around
              // this is built ahead of time and shows straight away.
              <Suspense>
                <LinkErrorNotice searchParams={searchParams} />
              </Suspense>
            }
          />
        </CardContent>
      </Card>

      {isDemoSignInAvailable() && (
        <DemoSignInForm
          caption={`Development only. Signs in as ${demoAccounts.northsideOwner.fullName} at the demo store, ${demoStores.northside.name}.`}
        />
      )}
    </main>
  );
}

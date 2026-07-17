import type * as __compactRuntime from '@midnight-ntwrk/compact-runtime';

export type Witnesses<PS> = {
  getAmount(context: __compactRuntime.WitnessContext<Ledger, PS>): [PS, bigint];
  getNetworkMean(context: __compactRuntime.WitnessContext<Ledger, PS>): [PS, bigint];
  getNetworkStddev(context: __compactRuntime.WitnessContext<Ledger, PS>): [PS, bigint];
  getZThresholdScaled(context: __compactRuntime.WitnessContext<Ledger, PS>): [PS, bigint];
}

export type ImpureCircuits<PS> = {
  attestAnomaly(context: __compactRuntime.CircuitContext<PS>,
                hotspotKeyHash_0: Uint8Array): __compactRuntime.CircuitResults<PS, []>;
  checkAnomaly(context: __compactRuntime.CircuitContext<PS>,
               hotspotKeyHash_0: Uint8Array): __compactRuntime.CircuitResults<PS, boolean>;
}

export type ProvableCircuits<PS> = {
  attestAnomaly(context: __compactRuntime.CircuitContext<PS>,
                hotspotKeyHash_0: Uint8Array): __compactRuntime.CircuitResults<PS, []>;
  checkAnomaly(context: __compactRuntime.CircuitContext<PS>,
               hotspotKeyHash_0: Uint8Array): __compactRuntime.CircuitResults<PS, boolean>;
}

export type PureCircuits = {
}

export type Circuits<PS> = {
  attestAnomaly(context: __compactRuntime.CircuitContext<PS>,
                hotspotKeyHash_0: Uint8Array): __compactRuntime.CircuitResults<PS, []>;
  checkAnomaly(context: __compactRuntime.CircuitContext<PS>,
               hotspotKeyHash_0: Uint8Array): __compactRuntime.CircuitResults<PS, boolean>;
}

export type Ledger = {
  anomalyFlags: {
    isEmpty(): boolean;
    size(): bigint;
    member(key_0: Uint8Array): boolean;
    lookup(key_0: Uint8Array): boolean;
    [Symbol.iterator](): Iterator<[Uint8Array, boolean]>
  };
}

export type ContractReferenceLocations = any;

export declare const contractReferenceLocations : ContractReferenceLocations;

export declare class Contract<PS = any, W extends Witnesses<PS> = Witnesses<PS>> {
  witnesses: W;
  circuits: Circuits<PS>;
  impureCircuits: ImpureCircuits<PS>;
  provableCircuits: ProvableCircuits<PS>;
  constructor(witnesses: W);
  initialState(context: __compactRuntime.ConstructorContext<PS>): __compactRuntime.ConstructorResult<PS>;
}

export declare function ledger(state: __compactRuntime.StateValue | __compactRuntime.ChargedState): Ledger;
export declare const pureCircuits: PureCircuits;

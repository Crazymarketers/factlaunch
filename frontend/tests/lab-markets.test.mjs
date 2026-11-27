import test from 'node:test';import assert from 'node:assert/strict';import {splitMarkets} from '../src/utils/labs.js';
test('separates target markets without splitting compound country names',()=>{assert.deepEqual(splitMarkets('Ghana and Trinidad and Tobago; Kenya\nBosnia and Herzegovina'),['Ghana','Trinidad and Tobago','Kenya','Bosnia and Herzegovina'])});
test('handles blank and comma-separated input',()=>{assert.deepEqual(splitMarkets(' Nigeria, Ghana ; '),['Nigeria','Ghana']);assert.deepEqual(splitMarkets(''),[])});

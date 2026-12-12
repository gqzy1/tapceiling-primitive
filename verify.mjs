import {createClient,abi} from 'genlayer-js'
import {studionet} from 'genlayer-js/chains'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

const read = file => readFileSync(new URL(file,import.meta.url),'utf8')
const record = JSON.parse(read('network.json'))
const {owner,address,transactions} = record
const code = read('contract.py')
const client = createClient({chain:studionet})
assert.equal(BigInt(await client.request({method:'eth_chainId',params:[]})),61999n)
assert.equal(createHash('sha256').update(code).digest('hex'),record.sha256)
assert.equal(await client.getContractCode(address),code)
const calls = Object.entries(transactions)
assert.equal(calls.length,3)
await Promise.all(calls.map(async ([label,entry])=>{
  const tx = await client.getTransaction({hash:entry.hash})
  assert.equal(tx.statusName,'FINALIZED')
  assert.equal(tx.result_name,'MAJORITY_AGREE')
  assert.equal(tx.consensus_data.leader_receipt.at(-1).execution_result,'SUCCESS')
  assert.equal(tx.leader_only,false)
  assert.ok(Object.values(tx.consensus_data.votes).includes('agree'))
  assert.equal(tx.from_address.toLowerCase(),owner.toLowerCase())
  assert.equal(tx.to_address.toLowerCase(),address.toLowerCase())
  if(label!=='deploy'){
    const bytes = Buffer.from(tx.data.calldata.base64,'base64')
    const call = Object.fromEntries(abi.calldata.decode(bytes))
    assert.equal(call[''] ?? call.method,entry.functionName)
    assert.deepEqual(call.args.map(x=>typeof x==='bigint'?Number(x):x),entry.args)
    assert.deepEqual(JSON.parse(read('example.json'))[label],{functionName:entry.functionName,args:entry.args})
  }
  console.log(label,entry.hash,'verified')
}))
const [last,entry] = calls.at(-1)
const raw = await client.readContract({address,functionName:'inspect',
  args:[owner,entry.args[0]],transactionHashVariant:'latest-final'})
assert.deepEqual(JSON.parse(raw),JSON.parse(read('state-'+last+'.json')))
console.log('Source and finalized state match.')

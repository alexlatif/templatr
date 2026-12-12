import React, {useState} from 'react';
import {registerRootComponent} from 'expo';
import {Button, ScrollView, StyleSheet, Text, TextInput, View} from 'react-native';

function App() {
  const [count, setCount] = useState(0);
  const [name, setName] = useState('');
  return <ScrollView contentContainerStyle={styles.content} keyboardShouldPersistTaps="handled">
    <Text accessibilityRole="header" style={styles.heading}>Mobile starter</Text>
    <Button title="Add one" onPress={() => setCount(value => value + 1)}/>
    <Text>Count: {count}</Text>
    <TextInput accessibilityLabel="Name" placeholder="Name" value={name} onChangeText={setName}
      autoCorrect={false} style={styles.input}/>
    {name.length > 0 && <Text>Hello, {name}</Text>}
    <View style={styles.section}><Text accessibilityRole="header">Next section</Text></View>
  </ScrollView>;
}

const styles = StyleSheet.create({
  content: {paddingTop: 74, paddingHorizontal: 24, paddingBottom: 80, gap: 20, backgroundColor: 'white'},
  heading: {fontSize: 24, fontWeight: '600'},
  input: {borderWidth: 1, borderColor: '#777', borderRadius: 6, padding: 10, color: '#222'},
  section: {minHeight: 840, justifyContent: 'flex-end'},
});

registerRootComponent(App);

# \devutils
### This folder contains: 
* An offline installer for windbg
* A large folder of common symbols for windbg

This is useful in the event of having access to an offline computer via an SSH tunnel, and requiring a debugger. This debugger is particularly useful as it can be attached to built processes and is not as heavy as debuggers with IDE's. It is also one of the only good options for Windows. As with other open source debuggers it is a nightmare to get all the dependancies required to do an offline install. 

It is important to note that symbols for SALERScope.exe are available in the SALERScope.pdb file in \release\staging. It is a good idea to add all of the *.pdb extension to the symbol path in windbg. 

If you ever are actually in the situation where you have to use this, god help you.